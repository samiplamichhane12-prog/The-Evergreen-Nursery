from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.accounting.models import Account
from apps.accounting.services import create_posted_entry
from .models import CustomerReturn, PurchaseBatch, StockLoss, StockMovement, StockRecord, SupplierReturn


def account(code, name, account_type):
    obj, _ = Account.objects.get_or_create(code=code, defaults={"name": name, "account_type": account_type})
    return obj


@transaction.atomic
def post_stock_loss(loss):
    if loss.status != "draft":
        raise ValidationError({"detail": "Only draft losses can be posted."})
    loss = StockLoss.objects.select_for_update().get(pk=loss.pk)
    stock = StockRecord.objects.select_for_update().get(variant=loss.variant)
    if stock.quantity < loss.quantity:
        raise ValidationError({"quantity": "Loss quantity exceeds available stock."})
    remaining = loss.quantity
    batches = list(PurchaseBatch.objects.select_for_update().filter(variant=loss.variant, quantity_remaining__gt=0).order_by("purchased_at", "id"))
    if sum((batch.quantity_remaining for batch in batches), Decimal("0")) < remaining:
        raise ValidationError({"quantity": "Loss quantity exceeds available purchase-batch quantity."})
    for batch in batches:
        if remaining <= 0:
            break
        allocated = min(remaining, batch.quantity_remaining)
        batch.quantity_remaining -= allocated
        batch.save(update_fields=["quantity_remaining"])
        remaining -= allocated
    stock.quantity -= loss.quantity
    stock._allow_stock_update = True
    stock.save(update_fields=["quantity", "updated_at"])
    StockMovement.objects.create(
        variant=loss.variant,
        quantity=loss.quantity,
        movement_type=StockMovement.MovementType.DAMAGE,
        reference=loss.reference,
        occurred_at=timezone.now(),
        unit_cost=loss.cost / loss.quantity if loss.quantity else Decimal("0"),
        user=loss.created_by,
        note=loss.custom_reason or loss.reason.name,
    )
    loss.status = "posted"
    loss.save(update_fields=["status"])
    expense = account("6100", "Stock Loss Expense", "expense")
    inventory = account("1300", "Inventory", "asset")
    create_posted_entry(
        number=f"{loss.reference}-JE",
        date=loss.date,
        description=f"Stock loss {loss.reference}",
        lines=[
            {"account": expense.id, "debit": loss.cost, "credit": "0"},
            {"account": inventory.id, "debit": "0", "credit": loss.cost},
        ],
        user=loss.created_by,
        source_type="StockLoss",
        source_id=loss.id,
    )
    return loss


@transaction.atomic
def inspect_customer_return(customer_return, accepted):
    customer_return = CustomerReturn.objects.select_for_update().get(pk=customer_return.pk)
    if customer_return.status == "posted":
        raise ValidationError({"detail": "Return is already posted."})
    customer_return.inspection_status = "accepted" if accepted else "rejected"
    if accepted:
        stock = StockRecord.objects.select_for_update().get(variant=customer_return.variant)
        stock.quantity += customer_return.quantity
        stock._allow_stock_update = True
        stock.save(update_fields=["quantity", "updated_at"])
        StockMovement.objects.create(
            variant=customer_return.variant,
            quantity=customer_return.quantity,
            movement_type=StockMovement.MovementType.REVERSAL,
            reference=customer_return.reference,
            occurred_at=timezone.now(),
            user=customer_return.created_by,
            note="Inspected customer return",
        )
    customer_return.status = "posted"
    customer_return.save(update_fields=["inspection_status", "status"])
    return customer_return


@transaction.atomic
def post_supplier_return(supplier_return):
    if supplier_return.status != "draft":
        raise ValidationError({"detail": "Only draft supplier returns can be posted."})
    supplier_return = SupplierReturn.objects.select_for_update().get(pk=supplier_return.pk)
    stock = StockRecord.objects.select_for_update().get(variant=supplier_return.variant)
    if stock.quantity < supplier_return.quantity:
        raise ValidationError({"quantity": "Return quantity exceeds available stock."})
    stock.quantity -= supplier_return.quantity
    stock._allow_stock_update = True
    stock.save(update_fields=["quantity", "updated_at"])
    StockMovement.objects.create(
        variant=supplier_return.variant,
        quantity=supplier_return.quantity,
        movement_type=StockMovement.MovementType.REVERSAL,
        reference=supplier_return.reference,
        occurred_at=timezone.now(),
        user=supplier_return.created_by,
        note="Supplier return",
    )
    supplier_return.status = "posted"
    supplier_return.save(update_fields=["status"])
    return supplier_return
