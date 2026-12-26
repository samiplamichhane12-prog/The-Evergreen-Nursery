# Generated foundation migration
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True)),
                ("description", models.TextField(blank=True)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["name"], "verbose_name_plural": "categories"},
        ),
        migrations.CreateModel(
            name="Product",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200)),
                ("description", models.TextField(blank=True)),
                ("attributes", models.JSONField(blank=True, default=dict)),
                ("images", models.JSONField(blank=True, default=list)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="products", to="inventory.category")),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="ProductVariant",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("sku", models.CharField(max_length=100, unique=True)),
                ("name", models.CharField(max_length=200)),
                ("attributes", models.JSONField(blank=True, default=dict)),
                ("barcode", models.CharField(blank=True, max_length=100)),
                ("reorder_level", models.DecimalField(decimal_places=3, default=Decimal("0"), max_digits=14, validators=[django.core.validators.MinValueValidator(Decimal("0"))])),
                ("is_active", models.BooleanField(default=True)),
                ("product", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="variants", to="inventory.product")),
            ],
            options={"ordering": ["sku"]},
        ),
        migrations.CreateModel(
            name="StockRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.DecimalField(decimal_places=3, default=Decimal("0"), max_digits=16, validators=[django.core.validators.MinValueValidator(Decimal("0"))])),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("variant", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="stock", to="inventory.productvariant")),
            ],
        ),
        migrations.CreateModel(
            name="PurchaseBatch",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity_original", models.DecimalField(decimal_places=3, max_digits=16)),
                ("quantity_remaining", models.DecimalField(decimal_places=3, max_digits=16)),
                ("unit_cost", models.DecimalField(decimal_places=4, max_digits=16)),
                ("purchased_at", models.DateTimeField()),
                ("reference", models.CharField(max_length=100)),
                ("variant", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="purchase_batches", to="inventory.productvariant")),
            ],
            options={"ordering": ["purchased_at", "id"]},
        ),
        migrations.CreateModel(
            name="StockMovement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.DecimalField(decimal_places=3, max_digits=16)),
                ("movement_type", models.CharField(choices=[("purchase", "Purchase"), ("sale", "Sale"), ("adjustment_in", "Adjustment in"), ("adjustment_out", "Adjustment out"), ("damage", "Damage"), ("reversal", "Reversal"), ("transfer", "Transfer")], max_length=20)),
                ("reference", models.CharField(max_length=100)),
                ("occurred_at", models.DateTimeField()),
                ("unit_cost", models.DecimalField(blank=True, decimal_places=4, max_digits=16, null=True)),
                ("note", models.CharField(blank=True, max_length=255)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="stock_movements", to=settings.AUTH_USER_MODEL)),
                ("variant", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="movements", to="inventory.productvariant")),
            ],
            options={"ordering": ["-occurred_at", "-id"]},
        ),
    ]
