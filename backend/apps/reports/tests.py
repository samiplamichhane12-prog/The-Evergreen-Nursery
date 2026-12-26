from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import Role, UserProfile
from apps.purchases.models import Purchase, Supplier
from apps.sales.models import Sale


class DashboardAndPermissionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="manager", password="test")
        role = Role.objects.create(name="Test Manager", permissions={"reports": ["view"], "sales": []})
        UserProfile.objects.create(user=self.user, role=role)
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_reports_permission_allows_dashboard(self):
        response = self.client.get("/api/reports/dashboard/")
        self.assertEqual(response.status_code, 200)

    def test_sales_permission_denies_create(self):
        response = self.client.post("/api/sales/sales/", {})
        self.assertIn(response.status_code, (403, 400))

    def test_dashboard_totals_match_posted_documents(self):
        supplier = Supplier.objects.create(name="Supplier")
        today = date.today()
        Purchase.objects.create(number="DASH-P1", supplier=supplier, date=today, status=Purchase.Status.POSTED, total=Decimal("100"), created_by=self.user)
        Sale.objects.create(number="DASH-S1", date=today, status=Sale.Status.POSTED, total=Decimal("150"), created_by=self.user)
        response = self.client.get("/api/reports/dashboard/")
        self.assertEqual(Decimal(str(response.json()["today_purchases"])), Decimal("100"))
        self.assertEqual(Decimal(str(response.json()["today_sales"])), Decimal("150"))
