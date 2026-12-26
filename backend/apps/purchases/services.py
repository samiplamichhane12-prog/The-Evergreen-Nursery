from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.inventory.models import PurchaseBatch, StockMovement, StockRecord
from .models import Purchase


@transaction.atomic
def post_purchase(purchase):
    if purchase.status != Purchase.Status.DRAFT:
        raise ValidationError({"detail": "Only draft purchases can be posted."})

    purchase = Purchase.objects.select_for_update().get(pk=purchase.pk)
    lines = list(purchase.lines.select_related("variant").select_for_update())
    if not lines:
        raise ValidationError({"lines": "At least one purchase line is required."})

    subtotal = sum((line.quantity * line.unit_cost for line in lines), Decimal("0"))
    tax = sum((line.tax for line in lines), Decimal("0"))

    for line in lines:
        quantity = line.quantity
        stock = StockRecord.objects.select_for_update().get(variant=line.variant)
        stock.quantity += quantity
        stock.save(update_fields=["quantity", "updated_at"])
        PurchaseBatch.objects.create(
            variant=line.variant,
            quantity_original=quantity,
            quantity_remaining=quantity,
            unit_cost=line.unit_cost,
            purchased_at=timezone.now(),
            reference=f"{purchase.number}:{line.pk}",
        )
        StockMovement.objects.create(
            variant=line.variant,
            quantity=quantity,
            movement_type=StockMovement.MovementType.PURCHASE,
            reference=purchase.number,
            occurred_at=timezone.now(),
            unit_cost=line.unit_cost,
            user=purchase.created_by,
        )

    purchase.subtotal = subtotal.quantize(Decimal("0.01"))
    purchase.tax = tax.quantize(Decimal("0.01"))
    purchase.total = (subtotal + tax).quantize(Decimal("0.01"))
    purchase.status = Purchase.Status.POSTED
    purchase.save(update_fields=["subtotal", "tax", "total", "status"])
    return purchase
