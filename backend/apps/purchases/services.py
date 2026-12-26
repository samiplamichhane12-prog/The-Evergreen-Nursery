from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.accounting.models import Account
from apps.accounting.services import create_posted_entry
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
    positive_costs = purchase.additional_expenses + purchase.allocated_labour + purchase.transportation
    if purchase.discount > positive_costs + subtotal:
        raise ValidationError({"discount": "Discount cannot exceed purchase charges."})
    landed_pool = positive_costs - purchase.discount
    purchase_total = subtotal + landed_pool + tax

    for index, line in enumerate(lines):
        quantity = line.quantity
        stock = StockRecord.objects.select_for_update().get(variant=line.variant)
        line_subtotal = quantity * line.unit_cost
        allocated_cost = (
            landed_pool * line_subtotal / subtotal if subtotal else Decimal("0")
        )
        landed_unit_cost = line.unit_cost + (allocated_cost / quantity if quantity else Decimal("0"))
        stock.quantity += quantity
        stock._allow_stock_update = True
        stock.save(update_fields=["quantity", "updated_at"])
        PurchaseBatch.objects.create(
            variant=line.variant,
            quantity_original=quantity,
            quantity_remaining=quantity,
            unit_cost=line.unit_cost,
            landed_unit_cost=landed_unit_cost.quantize(Decimal("0.0001")),
            supplier_name=purchase.supplier.name,
            purchase_bill=purchase.number,
            purchased_at=timezone.now(),
            reference=f"{purchase.number}:{line.pk}",
        )
        StockMovement.objects.create(
            variant=line.variant,
            quantity=quantity,
            movement_type=StockMovement.MovementType.PURCHASE,
            reference=purchase.number,
            occurred_at=timezone.now(),
            unit_cost=landed_unit_cost.quantize(Decimal("0.0001")),
            user=purchase.created_by,
        )

    purchase.subtotal = subtotal.quantize(Decimal("0.01"))
    purchase.tax = tax.quantize(Decimal("0.01"))
    purchase.total = purchase_total.quantize(Decimal("0.01"))
    if purchase.amount_paid < 0 or purchase.amount_paid > purchase.total:
        raise ValidationError({"amount_paid": "Paid amount must be between zero and purchase total."})
    purchase.remaining_payable = (purchase.total - purchase.amount_paid).quantize(Decimal("0.01"))
    purchase.status = Purchase.Status.POSTED
    purchase.save(update_fields=["subtotal", "tax", "total", "amount_paid", "remaining_payable", "status"])

    inventory = account("1300", "Inventory", "asset")
    payable = account("2000", "Accounts Payable", "liability")
    bill_lines = [
        {"account": inventory.id, "debit": purchase.total - purchase.tax, "credit": "0"},
        {"account": payable.id, "debit": "0", "credit": purchase.total},
    ]
    if purchase.tax:
        tax_asset = account("1401", "Recoverable Taxes", "asset")
        bill_lines.insert(1, {"account": tax_asset.id, "debit": purchase.tax, "credit": "0"})
    create_posted_entry(
        number=f"{purchase.number}-BILL",
        date=purchase.date,
        description=f"Purchase bill {purchase.number}",
        lines=bill_lines,
        user=purchase.created_by,
        source_type="Purchase",
        source_id=purchase.id,
        event_key=f"Purchase:{purchase.id}:bill",
    )
    if purchase.amount_paid:
        cash = account("1000", "Cash", "asset")
        create_posted_entry(
            number=f"{purchase.number}-PAY",
            date=purchase.date,
            description=f"Initial supplier payment for {purchase.number}",
            lines=[
                {"account": payable.id, "debit": purchase.amount_paid, "credit": "0"},
                {"account": cash.id, "debit": "0", "credit": purchase.amount_paid},
            ],
            user=purchase.created_by,
            source_type="Purchase",
            source_id=purchase.id,
            event_key=f"Purchase:{purchase.id}:initial-payment",
        )
    return purchase


def account(code, name, account_type):
    obj, _ = Account.objects.get_or_create(code=code, defaults={"name": name, "account_type": account_type})
    return obj


@transaction.atomic
def record_purchase_payment(purchase, *, date, amount, reference="", notes="", method="cash", user):
    purchase = Purchase.objects.select_for_update().get(pk=purchase.pk)
    amount = Decimal(str(amount))
    if amount <= 0:
        raise ValidationError({"amount": "Payment amount must be positive."})
    if purchase.status != Purchase.Status.POSTED:
        raise ValidationError({"detail": "Payments can only be recorded for posted purchases."})
    if amount > purchase.remaining_payable:
        raise ValidationError({"amount": "Payment cannot exceed remaining payable."})
    from .models import PurchasePayment
    PurchasePayment.objects.create(
        purchase=purchase,
        date=date,
        amount=amount,
        method=method,
        reference=reference,
        notes=notes,
        created_by=user,
    )
    purchase.amount_paid = (purchase.amount_paid + amount).quantize(Decimal("0.01"))
    purchase.remaining_payable = (purchase.total - purchase.amount_paid).quantize(Decimal("0.01"))
    purchase.save(update_fields=["amount_paid", "remaining_payable"])
    payable = account("2000", "Accounts Payable", "liability")
    cash = account("1000", "Cash", "asset")
    bank = account("1010", "Bank", "asset")
    digital = account("1020", "Digital Payments", "asset")
    paid_account = {"cash": cash, "bank": bank, "digital": digital}.get(method)
    if not paid_account:
        raise ValidationError({"method": "Supplier payments require cash, bank or digital payment."})
    create_posted_entry(
        number=f"{purchase.number}-PAY-{purchase.payments.count()}",
        date=date,
        description=f"Supplier payment for {purchase.number}",
        lines=[
            {"account": payable.id, "debit": amount, "credit": "0"},
            {"account": paid_account.id, "debit": "0", "credit": amount},
        ],
        user=user,
        source_type="PurchasePayment",
        source_id=purchase.payments.last().id,
        event_key=f"PurchasePayment:{purchase.payments.last().id}",
    )
    return purchase
