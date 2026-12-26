from rest_framework import serializers
from rest_framework.exceptions import ValidationError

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
            "subtotal", "tax", "total", "amount_paid", "remaining_receivable", "notes", "created_by", "lines",
        ]
        read_only_fields = [
            "status", "gross_amount", "item_discount", "discount_amount", "discount_percentage", "net_amount",
            "cogs", "gross_profit", "profit_margin", "subtotal", "tax", "total", "amount_paid",
            "remaining_receivable", "created_by",
        ]

    def create(self, validated_data):
        lines = validated_data.pop("lines")
        sale = Sale.objects.create(created_by=self.context["request"].user, **validated_data)
        SaleLine.objects.bulk_create([SaleLine(sale=sale, **line) for line in lines])
        return sale

    def update(self, instance, validated_data):
        if instance.status != Sale.Status.DRAFT:
            raise ValidationError({"detail": "Posted sales cannot be modified. Use an authorized reversal or correction."})
        lines = validated_data.pop("lines", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        if lines is not None:
            instance.lines.all().delete()
            SaleLine.objects.bulk_create([SaleLine(sale=instance, **line) for line in lines])
        return instance
