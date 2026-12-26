from rest_framework import serializers

from .models import BusinessSettings, Role


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "name", "description", "permissions", "is_active"]


class BusinessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessSettings
        fields = [
            "id", "name", "currency", "timezone", "ad_calendar", "bs_calendar_display",
            "fiscal_year_start_month", "pan_number", "vat_number", "invoice_tax_fields", "updated_at",
        ]
        read_only_fields = ["updated_at"]
