from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum
from django.db.models.functions import Coalesce


class Account(models.Model):
    class AccountType(models.TextChoices):
        ASSET = "asset", "Asset"
        LIABILITY = "liability", "Liability"
        EQUITY = "equity", "Equity"
        REVENUE = "revenue", "Revenue"
        EXPENSE = "expense", "Expense"

    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=200)
    account_type = models.CharField(max_length=20, choices=AccountType.choices)
    category = models.CharField(max_length=100, default="Other")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="children")
    is_posting = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["code"]
        indexes = [models.Index(fields=["account_type", "is_active"], name="acct_type_active_idx")]

    def __str__(self):
        return f"{self.code} - {self.name}"


class JournalEntry(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        POSTED = "posted", "Posted"
        REVERSED = "reversed", "Reversed"

    number = models.CharField(max_length=50, unique=True)
    date = models.DateField()
    description = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    source_type = models.CharField(max_length=100, blank=True)
    source_id = models.CharField(max_length=100, blank=True)
    event_key = models.CharField(max_length=150, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="journal_entries")
    reversed_entry = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="reversals")
    created_at = models.DateTimeField(auto_now_add=True)
    posted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["date", "status"], name="journal_date_status_idx")]
        constraints = [
            models.UniqueConstraint(fields=["event_key"], condition=~models.Q(event_key=""), name="unique_accounting_event"),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            previous = type(self).objects.get(pk=self.pk)
            if previous.status in (self.Status.POSTED, self.Status.REVERSED) and self.status == previous.status:
                update_fields = kwargs.get("update_fields")
                if previous.status == self.Status.POSTED and update_fields == ["reversed_entry"]:
                    pass
                else:
                    raise ValidationError("Posted journal entries cannot be edited.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.status in (self.Status.POSTED, self.Status.REVERSED):
            raise ValidationError("Posted journal entries cannot be deleted.")
        super().delete(*args, **kwargs)

    def clean(self):
        if self.status == self.Status.POSTED:
            totals = self.lines.aggregate(
                debit=Coalesce(Sum("debit"), Decimal("0")),
                credit=Coalesce(Sum("credit"), Decimal("0")),
            )
            if totals["debit"] != totals["credit"]:
                raise ValidationError("A posted journal entry must have equal debits and credits.")

    def __str__(self):
        return self.number


class JournalLine(models.Model):
    entry = models.ForeignKey(JournalEntry, on_delete=models.PROTECT, related_name="lines")
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="journal_lines")
    description = models.CharField(max_length=255, blank=True)
    debit = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    credit = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(debit__gte=0), name="journal_line_debit_nonnegative"),
            models.CheckConstraint(check=models.Q(credit__gte=0), name="journal_line_credit_nonnegative"),
            models.CheckConstraint(
                check=models.Q(debit__gt=0, credit=0) | models.Q(credit__gt=0, debit=0),
                name="journal_line_one_sided",
            ),
        ]
        indexes = [models.Index(fields=["account", "entry"], name="journal_account_entry_idx")]


class BankStatementLine(models.Model):
    statement_date = models.DateField()
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    reference = models.CharField(max_length=100, blank=True)
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="statement_lines")
    matched_entry = models.ForeignKey(JournalEntry, null=True, blank=True, on_delete=models.PROTECT)
    is_matched = models.BooleanField(default=False)

    class Meta:
        ordering = ["statement_date", "id"]


class TaxConfiguration(models.Model):
    name = models.CharField(max_length=100)
    rate = models.DecimalField(max_digits=8, decimal_places=4)
    is_inclusive = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
