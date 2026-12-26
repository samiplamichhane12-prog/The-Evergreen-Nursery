from django.db import models


class AttributeDefinition(models.Model):
    class AttributeType(models.TextChoices):
        TEXT = "text", "Text"
        NUMBER = "number", "Number"
        SELECT = "select", "Select"
        MULTI_SELECT = "multi_select", "Multi-select"
        BOOLEAN = "boolean", "Boolean"

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=100)
    attribute_type = models.CharField(max_length=20, choices=AttributeType.choices)
    unit = models.CharField(max_length=30, blank=True)
    allow_custom_options = models.BooleanField(default=False)
    is_required = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("code",)
        ordering = ["name"]

    def __str__(self):
        return self.name


class AttributeOption(models.Model):
    attribute = models.ForeignKey(AttributeDefinition, on_delete=models.CASCADE, related_name="options")
    label = models.CharField(max_length=200)
    value = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("attribute", "value")
        ordering = ["sort_order", "label"]


class CategoryAttribute(models.Model):
    category = models.ForeignKey("inventory.Category", on_delete=models.CASCADE, related_name="category_attributes")
    attribute = models.ForeignKey(AttributeDefinition, on_delete=models.CASCADE, related_name="categories")
    is_required = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("category", "attribute")
        ordering = ["sort_order", "attribute__name"]
