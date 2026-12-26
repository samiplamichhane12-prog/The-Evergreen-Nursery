from django.db import migrations


def seed(apps, schema_editor):
    Role = apps.get_model("accounts", "Role")
    modules = ["dashboard", "purchases", "sales", "inventory", "catalogue", "finance", "workforce", "accounting", "reports", "users"]
    roles = {
        "Owner / Administrator": {module: ["*"] for module in modules},
        "Manager": {module: ["view", "add", "change"] for module in modules},
        "Sales Staff": {"dashboard": ["view"], "sales": ["*"], "catalogue": ["view"], "customers": ["*"]},
        "Inventory Staff": {"dashboard": ["view"], "inventory": ["*"], "catalogue": ["*"], "purchases": ["view", "add"]},
        "Accountant": {"dashboard": ["view"], "accounting": ["*"], "finance": ["*"], "reports": ["*"], "purchases": ["view"], "sales": ["view"]},
    }
    for name, permissions in roles.items():
        Role.objects.get_or_create(name=name, defaults={"permissions": permissions})


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_businesssettings_fiscal_year_start_month_and_more")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
