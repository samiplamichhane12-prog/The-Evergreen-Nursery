from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from decimal import Decimal


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("inventory", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Customer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200)),
                ("phone", models.CharField(blank=True, max_length=30)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("address", models.TextField(blank=True)),
                ("tax_number", models.CharField(blank=True, max_length=50)),
                ("opening_receivable", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=18)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Sale",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.CharField(max_length=50, unique=True)),
                ("date", models.DateField()),
                ("status", models.CharField(choices=[("draft", "Draft"), ("posted", "Posted"), ("reversed", "Reversed")], default="draft", max_length=20)),
                ("subtotal", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=18)),
                ("tax", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=18)),
                ("total", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=18)),
                ("notes", models.CharField(blank=True, max_length=255)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ("customer", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="sales", to="sales.customer")),
            ],
        ),
        migrations.CreateModel(
            name="SaleLine",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.DecimalField(decimal_places=3, max_digits=16)),
                ("unit_price", models.DecimalField(decimal_places=4, max_digits=18)),
                ("tax", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=18)),
                ("sale", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="lines", to="sales.sale")),
                ("variant", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="inventory.productvariant")),
            ],
        ),
        migrations.CreateModel(
            name="FIFOAllocation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.DecimalField(decimal_places=3, max_digits=16)),
                ("unit_cost", models.DecimalField(decimal_places=4, max_digits=16)),
                ("batch", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="inventory.purchasebatch")),
                ("sale_line", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="fifo_allocations", to="sales.saleline")),
            ],
        ),
        migrations.AddConstraint(
            model_name="saleline",
            constraint=models.CheckConstraint(check=models.Q(quantity__gt=0), name="sale_line_quantity_positive"),
        ),
        migrations.AddConstraint(
            model_name="saleline",
            constraint=models.CheckConstraint(check=models.Q(unit_price__gte=0), name="sale_line_price_nonnegative"),
        ),
    ]
