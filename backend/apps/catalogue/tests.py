from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.inventory.models import Category, Product, ProductVariant
from apps.purchases.models import Purchase, PurchaseLine, Supplier
from apps.purchases.services import post_purchase
from apps.sales.models import Sale, SaleLine
from apps.sales.services import post_sale


class UniversalCatalogueTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="catalogue", password="test")

    def test_created_variant_is_reusable_by_purchase_and_sale(self):
        category, _ = Category.objects.get_or_create(name="Plants")
        product = Product.objects.create(name="Monstera", sku="MON-001", category=category)
        variant = ProductVariant.objects.create(
            product=product,
            sku="MON-001-M",
            name="Medium",
            size="Medium",
            plant_variety="Deliciosa",
        )

        supplier = Supplier.objects.create(name="Nursery Supply")
        purchase = Purchase.objects.create(number="CAT-PO-1", supplier=supplier, date=date(2026, 1, 1), created_by=self.user)
        PurchaseLine.objects.create(purchase=purchase, variant=variant, quantity=Decimal("5"), unit_cost=Decimal("100"))
        post_purchase(purchase)

        sale = Sale.objects.create(number="CAT-SO-1", date=date(2026, 1, 2), created_by=self.user)
        SaleLine.objects.create(sale=sale, variant=variant, quantity=Decimal("2"), unit_price=Decimal("150"))
        post_sale(sale)

        variant.stock.refresh_from_db()
        self.assertEqual(variant.stock.quantity, Decimal("3.000"))
        self.assertEqual(list(variant.purchase_batches.values_list("quantity_remaining", flat=True)), [Decimal("3.000")])
