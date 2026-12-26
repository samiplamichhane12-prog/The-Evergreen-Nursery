from django.db import migrations


def seed(apps, schema_editor):
    Category = apps.get_model("finance", "ExpenseCategory")
    for name in ["Rent", "Electricity", "Transportation", "Maintenance", "Packaging", "Other expenses"]:
        Category.objects.get_or_create(name=name)


def unseed(apps, schema_editor):
    Category = apps.get_model("finance", "ExpenseCategory")
    Category.objects.filter(name__in=["Rent", "Electricity", "Transportation", "Maintenance", "Packaging", "Other expenses"]).delete()


class Migration(migrations.Migration):
    dependencies = [("finance", "0002_expensecategory_expense_purchase_expense_category")]
    operations = [migrations.RunPython(seed, unseed)]
