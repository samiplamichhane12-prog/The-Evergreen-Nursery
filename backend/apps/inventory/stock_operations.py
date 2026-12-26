from rest_framework import serializers

from .models import CustomerReturn, LossReason, StockLoss, SupplierReturn


class LossReasonSerializer(serializers.ModelSerializer):
    class Meta:
        model = LossReason
        fields = "__all__"


class StockLossSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockLoss
        fields = "__all__"
        read_only_fields = ["status", "created_by"]


class CustomerReturnSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerReturn
        fields = "__all__"
        read_only_fields = ["inspection_status", "status", "created_by"]


class SupplierReturnSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierReturn
        fields = "__all__"
        read_only_fields = ["status", "created_by"]
