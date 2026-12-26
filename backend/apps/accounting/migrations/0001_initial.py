from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from decimal import Decimal


class Migration(migrations.Migration):
    initial = True

    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]

    operations = [
        migrations.CreateModel(
            name="Account",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=30, unique=True)),
                ("name", models.CharField(max_length=200)),
                ("account_type", models.CharField(choices=[("asset", "Asset"), ("liability", "Liability"), ("equity", "Equity"), ("revenue", "Revenue"), ("expense", "Expense")], max_length=20)),
                ("is_posting", models.BooleanField(default=True)),
                ("is_active", models.BooleanField(default=True)),
                ("description", models.CharField(blank=True, max_length=255)),
                ("parent", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="children", to="accounting.account")),
            ],
            options={"ordering": ["code"]},
        ),
        migrations.CreateModel(
            name="JournalEntry",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.CharField(max_length=50, unique=True)),
                ("date", models.DateField()),
                ("description", models.CharField(max_length=255)),
                ("status", models.CharField(choices=[("draft", "Draft"), ("posted", "Posted"), ("reversed", "Reversed")], default="draft", max_length=20)),
                ("source_type", models.CharField(blank=True, max_length=100)),
                ("source_id", models.CharField(blank=True, max_length=100)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("posted_at", models.DateTimeField(blank=True, null=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="journal_entries", to=settings.AUTH_USER_MODEL)),
                ("reversed_entry", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="reversals", to="accounting.journalentry")),
            ],
            options={"ordering": ["-date", "-id"]},
        ),
        migrations.CreateModel(
            name="JournalLine",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("description", models.CharField(blank=True, max_length=255)),
                ("debit", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=18)),
                ("credit", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=18)),
                ("account", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="journal_lines", to="accounting.account")),
                ("entry", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="lines", to="accounting.journalentry")),
            ],
        ),
        migrations.AddIndex(model_name="account", index=models.Index(fields=["account_type", "is_active"], name="acct_type_active_idx"),),
        migrations.AddIndex(model_name="journalentry", index=models.Index(fields=["date", "status"], name="journal_date_status_idx"),),
        migrations.AddIndex(model_name="journalline", index=models.Index(fields=["account", "entry"], name="journal_account_entry_idx"),),
        migrations.AddConstraint(model_name="journalline", constraint=models.CheckConstraint(check=models.Q(("debit__gte", 0)), name="journal_line_debit_nonnegative"),),
        migrations.AddConstraint(model_name="journalline", constraint=models.CheckConstraint(check=models.Q(("credit__gte", 0)), name="journal_line_credit_nonnegative"),),
        migrations.AddConstraint(model_name="journalline", constraint=models.CheckConstraint(check=(models.Q(debit__gt=0, credit=0) | models.Q(credit__gt=0, debit=0)), name="journal_line_one_sided"),),
    ]
