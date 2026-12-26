from django.contrib.auth import get_user_model
from datetime import date
from decimal import Decimal
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounting.models import Account
from apps.accounting.services import create_posted_entry
from .models import Role, UserProfile


class ActiveAccountPermissionTests(TestCase):
    def setUp(self):
        self.role = Role.objects.create(name="Restricted", permissions={"sales": ["view"]})
        self.user = get_user_model().objects.create_user(username="restricted", password="test")
        self.profile = UserProfile.objects.create(user=self.user, role=self.role)
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_inactive_user_is_denied(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        response = self.client.get("/api/sales/sales/")
        self.assertIn(response.status_code, (403, 401))

    def test_inactive_profile_is_denied(self):
        self.profile.is_active = False
        self.profile.save(update_fields=["is_active"])
        response = self.client.get("/api/sales/sales/")
        self.assertIn(response.status_code, (403, 401))

    def test_inactive_role_is_denied(self):
        self.role.is_active = False
        self.role.save(update_fields=["is_active"])
        response = self.client.get("/api/sales/sales/")
        self.assertIn(response.status_code, (403, 401))

    def test_unauthorized_action_is_denied(self):
        response = self.client.post("/api/sales/sales/", {})
        self.assertIn(response.status_code, (403, 400))

    def test_user_cannot_reverse_without_accounting_permission(self):
        asset, _ = Account.objects.get_or_create(code="1000", defaults={"name": "Cash", "account_type": "asset"})
        revenue, _ = Account.objects.get_or_create(code="4000", defaults={"name": "Plant Sales", "account_type": "revenue"})
        entry = create_posted_entry(
            number="JE-SEC-1",
            date=date(2026, 1, 1),
            description="Security",
            lines=[
                {"account": asset.id, "debit": "10", "credit": "0"},
                {"account": revenue.id, "debit": "0", "credit": "10"},
            ],
            user=self.user,
        )
        response = self.client.post(f"/api/accounting/journal-entries/{entry.id}/reverse/")
        self.assertIn(response.status_code, (403, 401))
