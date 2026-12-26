from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from apps.accounting.models import JournalEntry
from rest_framework.exceptions import ValidationError
from .serializers import SaleSerializer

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

    def test_discounts_profit_and_accounting_are_posted(self):
        sale = Sale.objects.create(number="SO-CALC-1", date=date(2026, 1, 2), bill_discount=Decimal("10"), created_by=self.user)
        SaleLine.objects.create(
            sale=sale,
            variant=self.variant,
            quantity=Decimal("4"),
            unit_price=Decimal("40"),
            discount=Decimal("10"),
        )
        post_sale(sale, [{"method": "cash", "amount": "140"}])
        sale.refresh_from_db()
        self.assertEqual(sale.gross_amount, Decimal("160.00"))
        self.assertEqual(sale.discount_amount, Decimal("20.00"))
        self.assertEqual(sale.net_amount, Decimal("140.00"))
        self.assertEqual(sale.cogs, Decimal("100.00"))
        self.assertEqual(sale.gross_profit, Decimal("40.00"))
        self.assertEqual(JournalEntry.objects.filter(source_type="Sale", source_id=str(sale.id)).count(), 2)

    def test_unavailable_stock_is_rejected(self):
        sale = Sale.objects.create(number="SO-NOSTOCK-1", date=date(2026, 1, 2), created_by=self.user)
        SaleLine.objects.create(sale=sale, variant=self.variant, quantity=Decimal("11"), unit_price=Decimal("40"))
        with self.assertRaises(ValidationError):
            post_sale(sale)

    def test_posted_sale_serializer_cannot_be_modified(self):
        sale = Sale.objects.create(number="SO-LOCK-1", date=date(2026, 1, 2), created_by=self.user)
        SaleLine.objects.create(sale=sale, variant=self.variant, quantity=Decimal("1"), unit_price=Decimal("40"))
        post_sale(sale)
        sale.refresh_from_db()
        with self.assertRaises(ValidationError):
            SaleSerializer(sale).update(sale, {"notes": "changed"})

    def test_duplicate_sale_posting_is_rejected(self):
        sale = Sale.objects.create(number="SO-DUP-1", date=date(2026, 1, 2), created_by=self.user)
        SaleLine.objects.create(sale=sale, variant=self.variant, quantity=Decimal("1"), unit_price=Decimal("40"))
        post_sale(sale)
        sale.refresh_from_db()
        with self.assertRaises(ValidationError):
            post_sale(sale)
