from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.core.exceptions import ValidationError as DjangoValidationError

from .models import Account, JournalEntry
from .services import create_posted_entry, reverse_posted_entry


class PostedJournalEntryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="accountant", password="test-password")
        self.asset, _ = Account.objects.get_or_create(code="1000", defaults={"name": "Cash", "account_type": "asset"})
        self.revenue, _ = Account.objects.get_or_create(code="4000", defaults={"name": "Plant Sales", "account_type": "revenue"})

    def test_balanced_entry_is_posted(self):
        entry = create_posted_entry(
            number="JE-1",
            date=date(2026, 1, 1),
            description="Cash sale",
            lines=[
                {"account": self.asset.id, "debit": "100.00", "credit": "0"},
                {"account": self.revenue.id, "debit": "0", "credit": "100.00"},
            ],
            user=self.user,
        )
        self.assertEqual(entry.status, JournalEntry.Status.POSTED)
        totals = entry.lines.aggregate(debit=Sum("debit"), credit=Sum("credit"))
        self.assertEqual(totals["debit"], Decimal("100.00"))
        self.assertEqual(totals["credit"], Decimal("100.00"))

    def test_unbalanced_entry_is_rejected(self):
        with self.assertRaises(ValidationError):
            create_posted_entry(
                number="JE-2",
                date=date(2026, 1, 1),
                description="Unbalanced",
                lines=[
                    {"account": self.asset.id, "debit": "100.00", "credit": "0"},
                    {"account": self.revenue.id, "debit": "0", "credit": "90.00"},
                ],
                user=self.user,
            )

    def test_reversal_creates_opposite_entry(self):
        entry = create_posted_entry(
            number="JE-3",
            date=date(2026, 1, 1),
            description="Cash sale",
            lines=[
                {"account": self.asset.id, "debit": "100.00", "credit": "0"},
                {"account": self.revenue.id, "debit": "0", "credit": "100.00"},
            ],
            user=self.user,
        )
        reversal = reverse_posted_entry(entry=entry, user=self.user)
        totals = reversal.lines.aggregate(debit=Sum("debit"), credit=Sum("credit"))
        self.assertEqual(totals["debit"], Decimal("100.00"))
        self.assertEqual(totals["credit"], Decimal("100.00"))

    def test_duplicate_source_event_is_rejected(self):
        lines = [
            {"account": self.asset.id, "debit": "100.00", "credit": "0"},
            {"account": self.revenue.id, "debit": "0", "credit": "100.00"},
        ]
        create_posted_entry(number="JE-DUP-1", date=date(2026, 1, 1), description="One", lines=lines, user=self.user, source_type="Test", source_id="1")
        with self.assertRaises(ValidationError):
            create_posted_entry(number="JE-DUP-2", date=date(2026, 1, 1), description="Two", lines=lines, user=self.user, source_type="Test", source_id="1")

    def test_posted_entry_cannot_be_edited(self):
        entry = create_posted_entry(
            number="JE-IMMUTABLE",
            date=date(2026, 1, 1),
            description="Immutable",
            lines=[
                {"account": self.asset.id, "debit": "100.00", "credit": "0"},
                {"account": self.revenue.id, "debit": "0", "credit": "100.00"},
            ],
            user=self.user,
        )
        entry.description = "Changed"
        with self.assertRaises(DjangoValidationError):
            entry.save()
