from django.db import migrations


def seed(apps, schema_editor):
    Account = apps.get_model("accounting", "Account")
    accounts = [
        ("1000", "Cash", "asset", "Cash"),
        ("1010", "Bank", "asset", "Bank"),
        ("1200", "Accounts Receivable", "asset", "Accounts Receivable"),
        ("1300", "Inventory", "asset", "Inventory"),
        ("1500", "Equipment", "asset", "Equipment"),
        ("2000", "Accounts Payable", "liability", "Accounts Payable"),
        ("2100", "Taxes Payable", "liability", "Taxes Payable"),
        ("2200", "Outstanding Wages", "liability", "Outstanding Wages"),
        ("3000", "Owner Capital", "equity", "Owner Capital"),
        ("3100", "Drawings", "equity", "Drawings"),
        ("3200", "Retained Earnings", "equity", "Retained Earnings"),
        ("4000", "Plant Sales", "revenue", "Plant Sales"),
        ("4010", "Pot Sales", "revenue", "Pot Sales"),
        ("4020", "Fertilizer Sales", "revenue", "Fertilizer Sales"),
        ("4090", "Other Revenue", "revenue", "Other Revenue"),
        ("5000", "Cost of Goods Sold", "expense", "Cost of Goods Sold"),
        ("6200", "Wages", "expense", "Wages"),
        ("6300", "Rent", "expense", "Rent"),
        ("6310", "Transportation", "expense", "Transportation"),
        ("6320", "Electricity", "expense", "Electricity"),
        ("6330", "Maintenance", "expense", "Maintenance"),
        ("6100", "Stock Loss", "expense", "Stock Loss"),
        ("6990", "Other Expenses", "expense", "Other Expenses"),
    ]
    for code, name, account_type, category in accounts:
        Account.objects.get_or_create(code=code, defaults={"name": name, "account_type": account_type, "category": category})


def unseed(apps, schema_editor):
    Account = apps.get_model("accounting", "Account")
    Account.objects.filter(code__in=[str(code) for code in range(1000, 7000)]).delete()


class Migration(migrations.Migration):
    dependencies = [("accounting", "0002_bankstatementline_taxconfiguration_account_category_and_more")]
    operations = [migrations.RunPython(seed, unseed)]
