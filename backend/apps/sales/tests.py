from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.inventory.models import Category, Product, ProductVariant
from apps.purchases.models import Purchase, PurchaseLine, Supplier
from apps.purchases.services import post_purchase
from .models import Sale, SaleLine
from .services import post_sale


class SalePostingTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="seller", password="test")
        category, _ = Category.objects.get_or_create(name="Plants")
        product = Product.objects.create(name="Rose", category=category)
        self.variant = ProductVariant.objects.create(product=product, sku="ROSE-1", name="Red Rose")
        supplier = Supplier.objects.create(name="Garden Supply")
        purchase = Purchase.objects.create(number="PO-1", supplier=supplier, date=date(2026, 1, 1), created_by=self.user)
        PurchaseLine.objects.create(purchase=purchase, variant=self.variant, quantity=Decimal("10"), unit_cost=Decimal("25"))
        post_purchase(purchase)

    def test_sale_uses_fifo_batches_and_updates_stock(self):
        sale = Sale.objects.create(number="SO-1", date=date(2026, 1, 2), created_by=self.user)
        line = SaleLine.objects.create(sale=sale, variant=self.variant, quantity=Decimal("4"), unit_price=Decimal("40"))
        post_sale(sale)
        sale.refresh_from_db()
        self.variant.stock.refresh_from_db()
        self.assertEqual(sale.status, Sale.Status.POSTED)
        self.assertEqual(sale.total, Decimal("160.00"))
        self.assertEqual(self.variant.stock.quantity, Decimal("6.000"))
        allocation = line.fifo_allocations.get()
        self.assertEqual(allocation.quantity, Decimal("4.000"))
        self.assertEqual(allocation.unit_cost, Decimal("25.0000"))
