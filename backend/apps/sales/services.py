from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.inventory.models import PurchaseBatch, StockMovement, StockRecord
from .models import FIFOAllocation, Sale


@transaction.atomic
def post_sale(sale):
    if sale.status != Sale.Status.DRAFT:
        raise ValidationError({"detail": "Only draft sales can be posted."})

    sale = Sale.objects.select_for_update().get(pk=sale.pk)
    lines = list(sale.lines.select_related("variant").select_for_update())
    if not lines:
        raise ValidationError({"lines": "At least one sale line is required."})

    subtotal = Decimal("0")
    tax = Decimal("0")
    for line in lines:
        remaining = line.quantity
        stock = StockRecord.objects.select_for_update().get(variant=line.variant)
        if stock.quantity < remaining:
            raise ValidationError({"lines": f"Insufficient stock for {line.variant.sku}."})

        batches = list(
            PurchaseBatch.objects.select_for_update()
            .filter(variant=line.variant, quantity_remaining__gt=0)
            .order_by("purchased_at", "id")
        )
        if sum((batch.quantity_remaining for batch in batches), Decimal("0")) < remaining:
            raise ValidationError({"lines": f"Insufficient purchase-batch quantity for {line.variant.sku}."})

        for batch in batches:
            if remaining <= 0:
                break
            allocated = min(remaining, batch.quantity_remaining)
            batch.quantity_remaining -= allocated
            batch.save(update_fields=["quantity_remaining"])
            FIFOAllocation.objects.create(
                sale_line=line,
                batch=batch,
                quantity=allocated,
                unit_cost=batch.unit_cost,
            )
            remaining -= allocated

        stock.quantity -= line.quantity
        stock._allow_stock_update = True
        stock.save(update_fields=["quantity", "updated_at"])
        StockMovement.objects.create(
            variant=line.variant,
            quantity=line.quantity,
            movement_type=StockMovement.MovementType.SALE,
            reference=sale.number,
            occurred_at=timezone.now(),
            user=sale.created_by,
        )
        subtotal += line.quantity * line.unit_price
        tax += line.tax

    sale.subtotal = subtotal.quantize(Decimal("0.01"))
    sale.tax = tax.quantize(Decimal("0.01"))
    sale.total = (subtotal + tax).quantize(Decimal("0.01"))
    sale.status = Sale.Status.POSTED
    sale.save(update_fields=["subtotal", "tax", "total", "status"])
    return sale
