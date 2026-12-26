from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.accounting.models import JournalEntry
from apps.sales.models import Customer
from .models import Category, CustomerReturn, LossReason, Product, ProductVariant, PurchaseBatch, StockLoss
from .operations import inspect_customer_return, post_stock_loss


class LossAndReturnTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="ops", password="test")
        category, _ = Category.objects.get_or_create(name="Plants")
        product = Product.objects.create(name="Rose", sku="ROSE-LR", category=category)
        self.variant = ProductVariant.objects.create(product=product, sku="ROSE-LR-S", name="Small")
        self.variant.stock.quantity = Decimal("10")
        self.variant.stock._allow_stock_update = True
        self.variant.stock.save(update_fields=["quantity"])
        PurchaseBatch.objects.create(
            variant=self.variant,
            quantity_original=Decimal("10"),
            quantity_remaining=Decimal("10"),
            unit_cost=Decimal("1"),
            landed_unit_cost=Decimal("1"),
            purchased_at=timezone.now(),
            reference="LR-TEST-BATCH",
        )

    def test_stock_loss_posts_movement_and_accounting(self):
        reason, _ = LossReason.objects.get_or_create(name="Dead plants")
        loss = StockLoss.objects.create(
            reference="LOSS-1", variant=self.variant, reason=reason, date=date(2026, 1, 1),
            quantity=Decimal("2"), cost=Decimal("50"), created_by=self.user,
        )
        post_stock_loss(loss)
        self.variant.stock.refresh_from_db()
        self.assertEqual(self.variant.stock.quantity, Decimal("8.000"))
        self.assertTrue(JournalEntry.objects.filter(source_type="StockLoss", source_id=str(loss.id)).exists())

    def test_customer_return_only_adds_stock_after_acceptance(self):
        customer = Customer.objects.create(name="Walk-in")
        customer_return = CustomerReturn.objects.create(
            reference="CR-1", customer=customer, variant=self.variant, date=date(2026, 1, 1),
            quantity=Decimal("3"), created_by=self.user,
        )
        inspect_customer_return(customer_return, accepted=True)
        self.variant.stock.refresh_from_db()
        self.assertEqual(self.variant.stock.quantity, Decimal("13.000"))
