from decimal import Decimal

from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.accounting.models import Account
from apps.accounting.services import create_posted_entry
from apps.inventory.models import PurchaseBatch
from .models import Expense


def account(code, name, account_type):
    obj, _ = Account.objects.get_or_create(code=code, defaults={"name": name, "account_type": account_type})
    return obj


@transaction.atomic
def post_expense(expense):
    expense = Expense.objects.select_for_update().get(pk=expense.pk)
    if expense.status != Expense.Status.DRAFT:
        raise ValidationError({"detail": "Only draft expenses can be posted."})
    if expense.category and expense.category.allocate_to_inventory:
        if not expense.purchase:
            raise ValidationError({"purchase": "Inventory allocation requires a purchase."})
        if expense.purchase.additional_expenses or expense.purchase.allocated_labour or expense.purchase.transportation:
            raise ValidationError({"detail": "Purchase charges are already recorded directly; avoid double counting."})
        batches = list(PurchaseBatch.objects.select_for_update().filter(purchase_bill=expense.purchase.number))
        total_quantity = sum((b.quantity_original for b in batches), Decimal("0"))
        if not batches or not total_quantity:
            raise ValidationError({"detail": "Purchase has no inventory batches for allocation."})
        for batch in batches:
            increment = expense.amount * batch.quantity_original / total_quantity
            batch.landed_unit_cost += increment / batch.quantity_original
            batch.save(update_fields=["landed_unit_cost"])

    credit_account = account("2000", "Accounts Payable", "liability")
    if expense.cash_bank_account:
        credit_account = account(
            "1000" if expense.cash_bank_account.account_kind == "cash" else "1010",
            expense.cash_bank_account.name,
            "asset",
        )
    create_posted_entry(
        number=f"{expense.number}-JE",
        date=expense.date,
        description=expense.description,
        lines=[
            {"account": expense.account_id, "debit": expense.amount, "credit": "0"},
            {"account": credit_account.id, "debit": "0", "credit": expense.amount},
        ],
        user=expense.created_by,
        source_type="Expense",
        source_id=expense.id,
    )
    expense.status = Expense.Status.POSTED
    expense.save(update_fields=["status"])
    return expense
