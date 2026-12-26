from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.inventory.models import Category, Product, ProductVariant
from .models import Purchase, PurchaseLine, Supplier
from .services import post_purchase


class PurchasePostingTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="buyer", password="test")
        category, _ = Category.objects.get_or_create(name="Plants")
        product = Product.objects.create(name="Rose", category=category)
        self.variant = ProductVariant.objects.create(product=product, sku="ROSE-1", name="Red Rose")
        self.supplier = Supplier.objects.create(name="Garden Supply")

    def test_post_purchase_creates_stock_and_batch(self):
        purchase = Purchase.objects.create(
            number="PO-1", supplier=self.supplier, date=date(2026, 1, 1),
            created_by=self.user,
        )
        PurchaseLine.objects.create(purchase=purchase, variant=self.variant, quantity=Decimal("10"), unit_cost=Decimal("25"))
        post_purchase(purchase)
        purchase.refresh_from_db()
        self.variant.stock.refresh_from_db()
        self.assertEqual(purchase.status, Purchase.Status.POSTED)
        self.assertEqual(purchase.total, Decimal("250.00"))
        self.assertEqual(self.variant.stock.quantity, Decimal("10.000"))
        batch = self.variant.purchase_batches.get()
        self.assertEqual(batch.quantity_remaining, Decimal("10.000"))
