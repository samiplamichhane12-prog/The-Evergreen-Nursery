from rest_framework import serializers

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


class AdditionalLabourSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdditionalLabour
        fields = "__all__"
