from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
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

    def save(self, *args, **kwargs):
        if self.pk:
            previous = type(self).objects.only("quantity").get(pk=self.pk).quantity
            if previous != self.quantity and not getattr(self, "_allow_stock_update", False):
                raise ValidationError("Stock quantity changes require an associated stock movement.")
        super().save(*args, **kwargs)


class PurchaseBatch(models.Model):
    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT, related_name="purchase_batches")
    quantity_original = models.DecimalField(max_digits=16, decimal_places=3)
    quantity_remaining = models.DecimalField(max_digits=16, decimal_places=3)
    unit_cost = models.DecimalField(max_digits=16, decimal_places=4)
    landed_unit_cost = models.DecimalField(max_digits=16, decimal_places=4, default=Decimal("0"))
    supplier_name = models.CharField(max_length=200, blank=True)
    purchase_bill = models.CharField(max_length=100, blank=True)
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

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValidationError("Stock movements are immutable.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Stock movements cannot be deleted.")


class OpeningStock(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        POSTED = "posted", "Posted"

    date = models.DateField()
    reference = models.CharField(max_length=100, unique=True)
    notes = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)


class OpeningStockLine(models.Model):
    opening_stock = models.ForeignKey(OpeningStock, on_delete=models.PROTECT, related_name="lines")
    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=16, decimal_places=3)
    unit_cost = models.DecimalField(max_digits=16, decimal_places=4)


class LossReason(models.Model):
    name = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)


class StockLoss(models.Model):
    reference = models.CharField(max_length=50, unique=True)
    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT)
    reason = models.ForeignKey(LossReason, on_delete=models.PROTECT)
    custom_reason = models.CharField(max_length=200, blank=True)
    date = models.DateField()
    quantity = models.DecimalField(max_digits=16, decimal_places=3)
    cost = models.DecimalField(max_digits=18, decimal_places=2)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, default="draft")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)


class CustomerReturn(models.Model):
    reference = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey("sales.Customer", null=True, blank=True, on_delete=models.PROTECT)
    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT)
    date = models.DateField()
    quantity = models.DecimalField(max_digits=16, decimal_places=3)
    reason = models.CharField(max_length=255, blank=True)
    inspection_status = models.CharField(max_length=20, default="pending")
    status = models.CharField(max_length=20, default="draft")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)


class SupplierReturn(models.Model):
    reference = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey("purchases.Supplier", on_delete=models.PROTECT)
    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT)
    date = models.DateField()
    quantity = models.DecimalField(max_digits=16, decimal_places=3)
    reason = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, default="draft")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
