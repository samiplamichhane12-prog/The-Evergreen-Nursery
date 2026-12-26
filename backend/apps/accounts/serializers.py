from rest_framework import serializers
from .models import BusinessSettings, Role, User, UserProfile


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


class UserManagementSerializer(serializers.ModelSerializer):
    role = serializers.PrimaryKeyRelatedField(source="erp_profile.role", queryset=Role.objects.all(), required=False)
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "email", "is_active", "password", "role"]

    def create(self, validated_data):
        profile_data = validated_data.pop("erp_profile", {})
        password = validated_data.pop("password", None)
        user = User.objects.create(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        profile, _ = UserProfile.objects.get_or_create(user=user)
        if "role" in profile_data:
            profile.role = profile_data["role"]
            profile.save(update_fields=["role"])
        return user

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("erp_profile", {})
        password = validated_data.pop("password", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        if password:
            instance.set_password(password)
        instance.save()
        if "role" in profile_data:
            profile, _ = UserProfile.objects.get_or_create(user=instance)
            profile.role = profile_data["role"]
            profile.save(update_fields=["role"])
        return instance
