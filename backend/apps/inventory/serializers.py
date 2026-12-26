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
        fields = [
            "id", "sku", "name", "attributes", "barcode", "plant_variety", "size", "color",
            "gradient_stops", "reorder_level", "is_active", "stock_quantity",
        ]


class ProductSerializer(serializers.ModelSerializer):
    variants = ProductVariantSerializer(many=True)

    class Meta:
        model = Product
        fields = ["id", "name", "sku", "category", "description", "image", "attributes", "images", "is_active", "variants"]

    def validate_sku(self, value):
        if not value:
            raise serializers.ValidationError("Product SKU is required.")
        return value

    def create(self, validated_data):
        variants = validated_data.pop("variants", [])
        product = Product.objects.create(**validated_data)
        for variant_data in variants:
            variant_data.pop("stock_quantity", None)
            ProductVariant.objects.create(product=product, **variant_data)
        return product

    def update(self, instance, validated_data):
        variants = validated_data.pop("variants", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if variants is not None:
            existing = {variant.id: variant for variant in instance.variants.all()}
            seen = set()
            for variant_data in variants:
                variant_id = variant_data.pop("id", None)
                variant_data.pop("stock_quantity", None)
                if variant_id and variant_id in existing:
                    variant = existing[variant_id]
                    for attr, value in variant_data.items():
                        setattr(variant, attr, value)
                    variant.save()
                    seen.add(variant_id)
                else:
                    variant = ProductVariant.objects.create(product=instance, **variant_data)
                    seen.add(variant.id)
            for variant_id, variant in existing.items():
                if variant_id not in seen:
                    variant.is_active = False
                    variant.save(update_fields=["is_active"])
        return instance


class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = "__all__"
        read_only_fields = ["user", "created_at"]
