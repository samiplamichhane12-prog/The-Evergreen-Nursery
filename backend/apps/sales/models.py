from decimal import Decimal

from django.conf import settings
from django.db import models


class Customer(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    tax_number = models.CharField(max_length=50, blank=True)
    opening_receivable = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Sale(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        POSTED = "posted", "Posted"
        REVERSED = "reversed", "Reversed"

    number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.PROTECT, related_name="sales")
    date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    gross_amount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    item_discount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    bill_discount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    discount_amount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    discount_percentage = models.DecimalField(max_digits=8, decimal_places=4, default=Decimal("0"))
    net_amount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    cogs = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    gross_profit = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    profit_margin = models.DecimalField(max_digits=8, decimal_places=4, default=Decimal("0"))
    subtotal = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    tax = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    total = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    amount_paid = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    remaining_receivable = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    notes = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)


class SaleLine(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.PROTECT, related_name="lines")
    variant = models.ForeignKey("inventory.ProductVariant", on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=16, decimal_places=3)
    unit_price = models.DecimalField(max_digits=18, decimal_places=4)
    discount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    tax = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(quantity__gt=0), name="sale_line_quantity_positive"),
            models.CheckConstraint(check=models.Q(unit_price__gte=0), name="sale_line_price_nonnegative"),
        ]


class FIFOAllocation(models.Model):
    sale_line = models.ForeignKey(SaleLine, on_delete=models.PROTECT, related_name="fifo_allocations")
    batch = models.ForeignKey("inventory.PurchaseBatch", on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=16, decimal_places=3)
    unit_cost = models.DecimalField(max_digits=16, decimal_places=4)


class SalePayment(models.Model):
    class Method(models.TextChoices):
        CASH = "cash", "Cash"
        BANK = "bank", "Bank"
        DIGITAL = "digital", "Digital"
        CREDIT = "credit", "Credit"

    sale = models.ForeignKey(Sale, on_delete=models.PROTECT, related_name="payments")
    method = models.CharField(max_length=20, choices=Method.choices)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    reference = models.CharField(max_length=100, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
