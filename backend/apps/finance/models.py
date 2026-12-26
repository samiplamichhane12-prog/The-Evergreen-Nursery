from decimal import Decimal

from django.conf import settings
from django.db import models


class ExpenseCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    is_purchase_related = models.BooleanField(default=False)
    allocate_to_inventory = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]


class CashBankAccount(models.Model):
    class AccountKind(models.TextChoices):
        CASH = "cash", "Cash"
        BANK = "bank", "Bank"

    name = models.CharField(max_length=200)
    account_kind = models.CharField(max_length=20, choices=AccountKind.choices)
    account_number = models.CharField(max_length=100, blank=True)
    opening_balance = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    is_active = models.BooleanField(default=True)


class Expense(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        POSTED = "posted", "Posted"
        REVERSED = "reversed", "Reversed"

    number = models.CharField(max_length=50, unique=True)
    date = models.DateField()
    payee = models.CharField(max_length=200)
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    category = models.ForeignKey(ExpenseCategory, null=True, blank=True, on_delete=models.PROTECT)
    purchase = models.ForeignKey("purchases.Purchase", null=True, blank=True, on_delete=models.PROTECT)
    account = models.ForeignKey("accounting.Account", on_delete=models.PROTECT, related_name="expenses")
    cash_bank_account = models.ForeignKey(CashBankAccount, null=True, blank=True, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
