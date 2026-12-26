from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import OpeningStock, PurchaseBatch, StockMovement, StockRecord


@transaction.atomic
def post_opening_stock(opening_stock):
    if opening_stock.status != OpeningStock.Status.DRAFT:
        raise ValidationError({"detail": "Only draft opening stock can be posted."})
    opening_stock = OpeningStock.objects.select_for_update().get(pk=opening_stock.pk)
    lines = list(opening_stock.lines.select_related("variant").select_for_update())
    if not lines:
        raise ValidationError({"lines": "At least one opening-stock line is required."})
    for line in lines:
        stock = StockRecord.objects.select_for_update().get(variant=line.variant)
        stock.quantity += line.quantity
        stock._allow_stock_update = True
        stock.save(update_fields=["quantity", "updated_at"])
        PurchaseBatch.objects.create(
            variant=line.variant,
            quantity_original=line.quantity,
            quantity_remaining=line.quantity,
            unit_cost=line.unit_cost,
            landed_unit_cost=line.unit_cost,
            supplier_name="Opening stock",
            purchase_bill=opening_stock.reference,
            purchased_at=timezone.now(),
            reference=opening_stock.reference,
        )
        StockMovement.objects.create(
            variant=line.variant,
            quantity=line.quantity,
            movement_type=StockMovement.MovementType.ADJUSTMENT_IN,
            reference=opening_stock.reference,
            occurred_at=timezone.now(),
            unit_cost=line.unit_cost,
            user=opening_stock.created_by,
            note="Opening stock",
        )
    opening_stock.status = OpeningStock.Status.POSTED
    opening_stock.save(update_fields=["status"])
    return opening_stock
