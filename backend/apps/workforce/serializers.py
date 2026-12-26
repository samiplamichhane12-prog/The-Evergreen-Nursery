from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import AdditionalLabour, Employee, WagePayment


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"


class WagePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = WagePayment
        fields = "__all__"
        read_only_fields = ["status", "created_by"]

    def update(self, instance, validated_data):
        if instance.status != "draft":
            raise ValidationError({"detail": "Posted wage payments cannot be modified."})
        return super().update(instance, validated_data)


class AdditionalLabourSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdditionalLabour
        fields = "__all__"
