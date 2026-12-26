from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounting.models import Account, JournalEntry
from .models import Expense
from .services import post_expense


class ExpenseTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="finance", password="test")

    def test_posted_expense_creates_balanced_journal(self):
        expense_account, _ = Account.objects.get_or_create(code="6300", defaults={"name": "Rent", "account_type": "expense"})
        expense = Expense.objects.create(
            number="EXP-1", date=date(2026, 1, 1), payee="Landlord", description="Rent",
            amount=Decimal("100"), account=expense_account, created_by=self.user,
        )
        post_expense(expense)
        expense.refresh_from_db()
        self.assertEqual(expense.status, Expense.Status.POSTED)
        self.assertTrue(JournalEntry.objects.filter(source_type="Expense", source_id=str(expense.id)).exists())
