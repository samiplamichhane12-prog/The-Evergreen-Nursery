from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.accounting.models import Account
from apps.accounting.services import create_posted_entry
from .models import WagePayment


def account(code, name, account_type):
    obj, _ = Account.objects.get_or_create(code=code, defaults={"name": name, "account_type": account_type})
    return obj


@transaction.atomic
def post_wage_payment(payment):
    payment = WagePayment.objects.select_for_update().get(pk=payment.pk)
    if payment.status != WagePayment.Status.DRAFT:
        raise ValidationError({"detail": "Only draft wage payments can be posted."})
    wage_expense = account("6200", "Wages Expense", "expense")
    cash = account("1000", "Cash", "asset")
    create_posted_entry(
        number=f"WAGE-{payment.id}-JE",
        date=payment.period_end,
        description=f"Wages for {payment.employee.name}",
        lines=[
            {"account": wage_expense.id, "debit": payment.net_amount, "credit": "0"},
            {"account": cash.id, "debit": "0", "credit": payment.net_amount},
        ],
        user=payment.created_by,
        source_type="WagePayment",
        source_id=payment.id,
    )
    payment.status = WagePayment.Status.POSTED
    payment.save(update_fields=["status"])
    return payment
