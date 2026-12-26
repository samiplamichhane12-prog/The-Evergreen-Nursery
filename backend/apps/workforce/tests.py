from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounting.models import JournalEntry
from .models import Employee, WagePayment
from .services import post_wage_payment


class WageTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="hr", password="test")

    def test_wage_payment_posts_accounting(self):
        employee = Employee.objects.create(name="Sam", employee_number="EMP-1")
        payment = WagePayment.objects.create(
            employee=employee, period_start=date(2026, 1, 1), period_end=date(2026, 1, 31),
            gross_amount=Decimal("100"), deductions=Decimal("0"), net_amount=Decimal("100"),
            created_by=self.user,
        )
        post_wage_payment(payment)
        payment.refresh_from_db()
        self.assertEqual(payment.status, WagePayment.Status.POSTED)
        self.assertTrue(JournalEntry.objects.filter(source_type="WagePayment", source_id=str(payment.id)).exists())
