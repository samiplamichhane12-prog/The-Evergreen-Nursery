import uuid

from django.db import transaction
from django.utils import timezone
from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import BasePermission
from rest_framework.response import Response

from apps.accounts.permissions_by_module import module_permission
from apps.purchases.models import Purchase
from apps.sales.models import Sale
from .models import Device, SyncConflict, SyncRecord


class SyncTransactionPermission(BasePermission):
    module_by_transaction_type = {
        "sale": "sales",
        "purchase": "purchases",
    }

    def has_permission(self, request, view):
        if not permissions.IsAuthenticated().has_permission(request, view):
            return False

        module = self.module_by_transaction_type.get(request.data.get("transaction_type"))
        if module:
            return module_permission(module)().has_permission(request, view)
        return True


def unique_sync_number(model, prefix):
    while True:
        number = f"{prefix}-{uuid.uuid4().hex}"
        if not model.objects.filter(number=number).exists():
            return number


@api_view(["POST"])
@permission_classes([SyncTransactionPermission])
@transaction.atomic
def submit(request):
    data = request.data
    device_uuid = data.get("device_uuid")
    idempotency_key = data.get("idempotency_key")
    if not device_uuid or not idempotency_key:
        return Response({"detail": "device_uuid and idempotency_key are required.", "status": "failed"}, status=400)

    existing = SyncRecord.objects.filter(idempotency_key=idempotency_key).first()
    if existing:
        return Response({"status": "synced" if existing.status == "synced" else existing.status, "server_reference": existing.server_reference, "detail": existing.error})

    device, _ = Device.objects.get_or_create(uuid=device_uuid, defaults={"user": request.user})
    if device.user_id != request.user.id:
        return Response({"status": "conflict", "detail": "Device belongs to another user."}, status=403)
    device.last_seen_at = timezone.now()
    device.save(update_fields=["last_seen_at"])

    record = SyncRecord.objects.create(
        uuid=data.get("uuid"),
        idempotency_key=idempotency_key,
        device=device,
        user=request.user,
        transaction_type=data.get("transaction_type", ""),
        payload=data.get("payload") or {},
        status="received",
    )

    transaction_type = record.transaction_type
    payload = record.payload
    if transaction_type not in ("sale", "purchase"):
        record.status = "conflict"
        record.error = "Unsupported provisional transaction type."
        record.save(update_fields=["status", "error"])
        SyncConflict.objects.create(sync_record=record, reason=record.error)
        return Response({"status": "conflict", "detail": record.error})

    try:
        with transaction.atomic():
            if transaction_type == "sale":
                sale = Sale.objects.create(
                    number=unique_sync_number(Sale, "SYNC-SO"),
                    customer_id=payload.get("customer") or None,
                    date=payload["date"],
                    bill_discount=payload.get("bill_discount", 0),
                    notes=f"Synced from {record.uuid}",
                    created_by=request.user,
                )
                from apps.sales.models import SaleLine
                from apps.sales.services import post_sale
                for line in payload.get("lines", []):
                    SaleLine.objects.create(
                        sale=sale,
                        variant_id=line["variant"],
                        quantity=line["quantity"],
                        unit_price=line["unit_price"],
                        discount=line.get("discount", 0),
                        tax=line.get("tax", 0),
                    )
                post_sale(sale, payload.get("payments"))
                reference = sale.number
            else:
                purchase = Purchase.objects.create(
                    number=unique_sync_number(Purchase, "SYNC-PO"),
                    supplier_id=payload["supplier"],
                    date=payload["date"],
                    additional_expenses=payload.get("additional_expenses", 0),
                    allocated_labour=payload.get("allocated_labour", 0),
                    transportation=payload.get("transportation", 0),
                    discount=payload.get("discount", 0),
                    amount_paid=payload.get("amount_paid", 0),
                    created_by=request.user,
                )
                from apps.purchases.models import PurchaseLine
                from apps.purchases.services import post_purchase
                for line in payload.get("lines", []):
                    PurchaseLine.objects.create(
                        purchase=purchase,
                        variant_id=line["variant"],
                        quantity=line["quantity"],
                        unit_cost=line["unit_cost"],
                        tax=line.get("tax", 0),
                    )
                post_purchase(purchase)
                reference = purchase.number
    except Exception as exc:
        record.status = "conflict"
        record.error = str(exc)
        record.save(update_fields=["status", "error"])
        SyncConflict.objects.create(sync_record=record, reason=record.error)
        return Response({"status": "conflict", "detail": record.error})

    record.status = "synced"
    record.server_reference = reference
    record.save(update_fields=["status", "server_reference"])
    return Response({"status": "synced", "server_reference": reference})
