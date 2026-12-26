from decimal import Decimal

from django.conf import settings
from django.db import models


class Employee(models.Model):
    class WageType(models.TextChoices):
        DAILY = "daily", "Daily"
        MONTHLY = "monthly", "Monthly"
        HOURLY = "hourly", "Hourly"

    name = models.CharField(max_length=200)
    employee_number = models.CharField(max_length=50, unique=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    designation = models.CharField(max_length=100, blank=True)
    wage_type = models.CharField(max_length=20, choices=WageType.choices, default=WageType.MONTHLY)
    hourly_rate = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    daily_rate = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    monthly_salary = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    base_wage = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    hire_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)


class WagePayment(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        POSTED = "posted", "Posted"
        REVERSED = "reversed", "Reversed"

    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="wage_payments")
    period_start = models.DateField()
    period_end = models.DateField()
    gross_amount = models.DecimalField(max_digits=18, decimal_places=2)
    deductions = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0"))
    net_amount = models.DecimalField(max_digits=18, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)


class AdditionalLabour(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="additional_labour")
    date = models.DateField()
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    is_paid = models.BooleanField(default=False)
