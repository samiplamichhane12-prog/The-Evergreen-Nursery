from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Category, OpeningStock, OpeningStockLine, Product, ProductVariant, StockMovement
from .services import post_opening_stock


class OpeningStockAndLedgerTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="warehouse", password="test")
        category, _ = Category.objects.get_or_create(name="Plants")
        product = Product.objects.create(name="Fern", sku="FERN-1", category=category)
        self.variant = ProductVariant.objects.create(product=product, sku="FERN-1-S", name="Small")

    def test_opening_stock_creates_stock_batch_and_movement(self):
        opening = OpeningStock.objects.create(date=date(2026, 1, 1), reference="OS-1", created_by=self.user)
        OpeningStockLine.objects.create(opening_stock=opening, variant=self.variant, quantity=Decimal("8"), unit_cost=Decimal("30"))
        post_opening_stock(opening)
        opening.refresh_from_db()
        self.variant.stock.refresh_from_db()
        self.assertEqual(opening.status, OpeningStock.Status.POSTED)
        self.assertEqual(self.variant.stock.quantity, Decimal("8.000"))
        self.assertEqual(self.variant.purchase_batches.get().landed_unit_cost, Decimal("30.0000"))

    def test_stock_movement_is_immutable(self):
        movement = StockMovement.objects.create(
            variant=self.variant,
            quantity=Decimal("1"),
            movement_type=StockMovement.MovementType.ADJUSTMENT_IN,
            reference="OS-IMMUTABLE",
            occurred_at="2026-01-01T00:00:00Z",
            user=self.user,
        )
        movement.note = "changed"
        with self.assertRaises(ValidationError):
            movement.save()
