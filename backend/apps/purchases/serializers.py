from rest_framework import serializers

from .models import Purchase, PurchaseLine, Supplier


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
        fields = ["id", "number", "supplier", "date", "supplier_reference", "status", "subtotal", "tax", "total", "notes", "created_by", "lines"]
        read_only_fields = ["status", "subtotal", "tax", "total", "created_by"]

    def create(self, validated_data):
        lines = validated_data.pop("lines")
        purchase = Purchase.objects.create(created_by=self.context["request"].user, **validated_data)
        PurchaseLine.objects.bulk_create([PurchaseLine(purchase=purchase, **line) for line in lines])
        return purchase
