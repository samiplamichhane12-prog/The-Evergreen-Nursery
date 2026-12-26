from django.db import migrations


def create_categories(apps, schema_editor):
    Category = apps.get_model("inventory", "Category")
    for name in ["Plants", "Pots", "Fertilizers", "Tools", "Growing Media", "Other Products"]:
        Category.objects.get_or_create(name=name)


def remove_seed_categories(apps, schema_editor):
    Category = apps.get_model("inventory", "Category")
    Category.objects.filter(name__in=["Plants", "Pots", "Fertilizers", "Tools", "Growing Media", "Other Products"]).delete()


class Migration(migrations.Migration):
    dependencies = [("inventory", "0002_product_image_product_sku_productvariant_color_and_more")]

    operations = [migrations.RunPython(create_categories, remove_seed_categories)]
