from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    phone = models.CharField(max_length=30, blank=True)


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=255, blank=True)
    permissions = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    user = models.OneToOneField("accounts.User", on_delete=models.CASCADE, related_name="erp_profile")
    role = models.ForeignKey(Role, null=True, blank=True, on_delete=models.PROTECT, related_name="users")
    phone = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)


class BusinessSettings(models.Model):
    name = models.CharField(max_length=200)
    currency = models.CharField(max_length=10, default="NPR")
    timezone = models.CharField(max_length=100, default="Asia/Kathmandu")
    ad_calendar = models.BooleanField(default=True)
    bs_calendar_display = models.BooleanField(default=False)
    fiscal_year_start_month = models.PositiveSmallIntegerField(default=4)
    pan_number = models.CharField(max_length=50, blank=True)
    vat_number = models.CharField(max_length=50, blank=True)
    invoice_tax_fields = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "business settings"
