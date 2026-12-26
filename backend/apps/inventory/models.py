from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=100, unique=True, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    description = models.TextField(blank=True)
    image = models.URLField(blank=True)
    attributes = models.JSONField(default=dict, blank=True)
    images = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    sku = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    attributes = models.JSONField(default=dict, blank=True)
    barcode = models.CharField(max_length=100, blank=True)
    plant_variety = models.CharField(max_length=200, blank=True)
    size = models.CharField(max_length=100, blank=True)
    color = models.CharField(max_length=100, blank=True)
    gradient_stops = models.JSONField(default=list, blank=True)
    reorder_level = models.DecimalField(
        max_digits=14, decimal_places=3, default=Decimal("0"), validators=[MinValueValidator(Decimal("0"))]
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sku"]

    def __str__(self):
        return f"{self.name} ({self.sku})"


class StockRecord(models.Model):
    variant = models.OneToOneField(ProductVariant, on_delete=models.PROTECT, related_name="stock")
    quantity = models.DecimalField(
        max_digits=16, decimal_places=3, default=Decimal("0"), validators=[MinValueValidator(Decimal("0"))]
    )
    updated_at = models.DateTimeField(auto_now=True)


class PurchaseBatch(models.Model):
    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT, related_name="purchase_batches")
    quantity_original = models.DecimalField(max_digits=16, decimal_places=3)
    quantity_remaining = models.DecimalField(max_digits=16, decimal_places=3)
    unit_cost = models.DecimalField(max_digits=16, decimal_places=4)
    purchased_at = models.DateTimeField()
    reference = models.CharField(max_length=100)

    class Meta:
        ordering = ["purchased_at", "id"]


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        PURCHASE = "purchase", "Purchase"
        SALE = "sale", "Sale"
        ADJUSTMENT_IN = "adjustment_in", "Adjustment in"
        ADJUSTMENT_OUT = "adjustment_out", "Adjustment out"
        DAMAGE = "damage", "Damage"
        REVERSAL = "reversal", "Reversal"
        TRANSFER = "transfer", "Transfer"

    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT, related_name="movements")
    quantity = models.DecimalField(max_digits=16, decimal_places=3)
    movement_type = models.CharField(max_length=20, choices=MovementType.choices)
    reference = models.CharField(max_length=100)
    occurred_at = models.DateTimeField()
    unit_cost = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="stock_movements",
    )
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-occurred_at", "-id"]
