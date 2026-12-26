from rest_framework import serializers

from .models import AttributeDefinition, AttributeOption, CategoryAttribute


class AttributeOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttributeOption
        fields = ["id", "attribute", "label", "value", "is_active", "sort_order"]


class AttributeDefinitionSerializer(serializers.ModelSerializer):
    options = AttributeOptionSerializer(many=True, read_only=True)

    class Meta:
        model = AttributeDefinition
        fields = ["id", "name", "code", "attribute_type", "unit", "allow_custom_options", "is_required", "is_active", "options"]


class CategoryAttributeSerializer(serializers.ModelSerializer):
    attribute_detail = AttributeDefinitionSerializer(source="attribute", read_only=True)

    class Meta:
        model = CategoryAttribute
        fields = ["id", "category", "attribute", "attribute_detail", "is_required", "sort_order"]
