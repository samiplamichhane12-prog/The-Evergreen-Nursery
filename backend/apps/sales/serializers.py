from rest_framework import serializers

from .models import Customer, Sale, SaleLine, SalePayment


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"


class SaleLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = SaleLine
        fields = ["id", "variant", "quantity", "unit_price", "discount", "tax"]


class SaleSerializer(serializers.ModelSerializer):
    lines = SaleLineSerializer(many=True)

    class Meta:
        model = Sale
        fields = [
            "id", "number", "customer", "date", "status", "gross_amount", "item_discount", "bill_discount",
            "discount_amount", "discount_percentage", "net_amount", "cogs", "gross_profit", "profit_margin",
            "subtotal", "tax", "total", "notes", "created_by", "lines",
        ]
        read_only_fields = [
            "status", "gross_amount", "item_discount", "discount_amount", "discount_percentage", "net_amount",
            "cogs", "gross_profit", "profit_margin", "subtotal", "tax", "total", "created_by",
        ]

    def create(self, validated_data):
        lines = validated_data.pop("lines")
        sale = Sale.objects.create(created_by=self.context["request"].user, **validated_data)
        SaleLine.objects.bulk_create([SaleLine(sale=sale, **line) for line in lines])
        return sale
