from rest_framework import serializers

from .models import OpeningStock, OpeningStockLine


class OpeningStockLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = OpeningStockLine
        fields = ["id", "variant", "quantity", "unit_cost"]


class OpeningStockSerializer(serializers.ModelSerializer):
    lines = OpeningStockLineSerializer(many=True)

    class Meta:
        model = OpeningStock
        fields = ["id", "date", "reference", "notes", "status", "created_by", "lines"]
        read_only_fields = ["status", "created_by"]

    def create(self, validated_data):
        lines = validated_data.pop("lines")
        opening = OpeningStock.objects.create(created_by=self.context["request"].user, **validated_data)
        OpeningStockLine.objects.bulk_create([OpeningStockLine(opening_stock=opening, **line) for line in lines])
        return opening
