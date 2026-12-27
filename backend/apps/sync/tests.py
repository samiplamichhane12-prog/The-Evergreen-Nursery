from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import Role, UserProfile
from apps.inventory.models import Category, Product, ProductVariant
from apps.purchases.models import Purchase, PurchaseLine, Supplier
from apps.sales.models import Sale, SaleLine


class SyncApiTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(username="sync", password="test", email="")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_duplicate_upload_returns_existing_result(self):
        payload = {
            "uuid": "tx-1",
            "idempotency_key": "idem-1",
            "device_uuid": "device-1",
            "transaction_type": "unsupported",
            "payload": {},
        }
        first = self.client.post("/api/sync/transactions/", payload, format="json")
        second = self.client.post("/api/sync/transactions/", payload, format="json")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.json()["status"], "conflict")
        self.assertEqual(second.json()["status"], "conflict")


class SyncTransactionPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def create_user(self, username, permissions):
        user = get_user_model().objects.create_user(username=username, password="test")
        role = Role.objects.create(name=f"{username} role", permissions=permissions)
        UserProfile.objects.create(user=user, role=role)
        return user

    def post_transaction(self, user, transaction_type):
        self.client.force_authenticate(user)
        return self.client.post(
            "/api/sync/transactions/",
            {
                "uuid": f"{transaction_type}-uuid",
                "idempotency_key": f"{transaction_type}-idem",
                "device_uuid": f"{transaction_type}-device",
                "transaction_type": transaction_type,
                "payload": {},
            },
            format="json",
        )

    def test_sale_requires_sales_add_permission(self):
        denied = self.create_user("sale-denied", {"sales": ["view"]})
        allowed = self.create_user("sale-allowed", {"sales": ["add"]})

        self.assertEqual(self.post_transaction(denied, "sale").status_code, 403)
        self.assertNotEqual(self.post_transaction(allowed, "sale").status_code, 403)

    def test_purchase_requires_purchases_add_permission(self):
        denied = self.create_user("purchase-denied", {"purchases": ["view"]})
        allowed = self.create_user("purchase-allowed", {"purchases": ["add"]})

        self.assertEqual(self.post_transaction(denied, "purchase").status_code, 403)
        self.assertNotEqual(self.post_transaction(allowed, "purchase").status_code, 403)


class SyncTransactionRollbackTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(username="sync-rollback", password="test", email="")
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        category = Category.objects.create(name="Rollback category")
        product = Product.objects.create(name="Rollback plant", category=category)
        self.variant = ProductVariant.objects.create(product=product, sku="ROLLBACK-1", name="Rollback variant")

    def test_failed_sale_rolls_back_sale_and_lines(self):
        response = self.client.post(
            "/api/sync/transactions/",
            {
                "uuid": "failed-sale",
                "idempotency_key": "failed-sale-idem",
                "device_uuid": "failed-sale-device",
                "transaction_type": "sale",
                "payload": {
                    "date": "2026-01-01",
                    "lines": [{"variant": self.variant.id, "quantity": "1", "unit_price": "100"}],
                },
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "conflict")
        self.assertEqual(Sale.objects.count(), 0)
        self.assertEqual(SaleLine.objects.count(), 0)

    def test_failed_purchase_rolls_back_purchase_lines_and_posting_changes(self):
        supplier = Supplier.objects.create(name="Rollback supplier")
        response = self.client.post(
            "/api/sync/transactions/",
            {
                "uuid": "failed-purchase",
                "idempotency_key": "failed-purchase-idem",
                "device_uuid": "failed-purchase-device",
                "transaction_type": "purchase",
                "payload": {
                    "supplier": supplier.id,
                    "date": "2026-01-01",
                    "amount_paid": "999",
                    "lines": [{"variant": self.variant.id, "quantity": "1", "unit_cost": "10"}],
                },
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "conflict")
        self.assertEqual(Purchase.objects.count(), 0)
        self.assertEqual(PurchaseLine.objects.count(), 0)
