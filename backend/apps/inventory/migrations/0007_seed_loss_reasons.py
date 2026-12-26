from django.db import migrations


def seed(apps, schema_editor):
    LossReason = apps.get_model("inventory", "LossReason")
    for name in ["Dead plants", "Damaged plants", "Diseased plants", "Broken products", "Other"]:
        LossReason.objects.get_or_create(name=name)


def unseed(apps, schema_editor):
    LossReason = apps.get_model("inventory", "LossReason")
    LossReason.objects.filter(name__in=["Dead plants", "Damaged plants", "Diseased plants", "Broken products", "Other"]).delete()


class Migration(migrations.Migration):
    dependencies = [("inventory", "0006_lossreason_supplierreturn_stockloss_customerreturn")]
    operations = [migrations.RunPython(seed, unseed)]
