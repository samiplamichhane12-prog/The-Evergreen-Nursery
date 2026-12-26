from rest_framework import serializers

from .models import Category, Product, ProductVariant, StockMovement, StockRecord


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description", "is_active"]


class ProductVariantSerializer(serializers.ModelSerializer):
    stock_quantity = serializers.SerializerMethodField()

    def get_stock_quantity(self, obj):
        stock = getattr(obj, "stock", None)
        return stock.quantity if stock else "0.000"

    class Meta:
        model = ProductVariant
        fields = ["id", "sku", "name", "attributes", "barcode", "reorder_level", "is_active", "stock_quantity"]


class ProductSerializer(serializers.ModelSerializer):
    variants = ProductVariantSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "category", "description", "attributes", "images", "is_active", "variants"]


class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = "__all__"
        read_only_fields = ["user", "created_at"]
