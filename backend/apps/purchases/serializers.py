from rest_framework import serializers

from .models import Purchase, PurchaseLine, PurchasePayment, Supplier


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = "__all__"


class PurchaseLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseLine
        fields = ["id", "variant", "quantity", "unit_cost", "tax"]


class PurchaseSerializer(serializers.ModelSerializer):
    lines = PurchaseLineSerializer(many=True)

    class Meta:
        model = Purchase
        fields = [
            "id", "number", "supplier", "date", "supplier_reference", "status", "subtotal", "tax",
            "additional_expenses", "allocated_labour", "transportation", "discount", "total",
            "amount_paid", "remaining_payable", "notes", "created_by", "lines",
        ]
        read_only_fields = ["status", "subtotal", "tax", "total", "remaining_payable", "created_by"]

    def create(self, validated_data):
        lines = validated_data.pop("lines")
        purchase = Purchase.objects.create(created_by=self.context["request"].user, **validated_data)
        PurchaseLine.objects.bulk_create([PurchaseLine(purchase=purchase, **line) for line in lines])
        return purchase


class PurchasePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchasePayment
        fields = ["id", "purchase", "date", "amount", "reference", "notes", "created_by", "created_at"]
        read_only_fields = ["purchase", "created_by", "created_at"]
