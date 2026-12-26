from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from apps.accounts.models import Role, User, UserProfile
from apps.accounting.models import JournalEntry
from apps.finance.models import Expense
from apps.inventory.models import StockMovement
from apps.purchases.models import Purchase
from apps.sales.models import Sale
from apps.workforce.models import WagePayment
from .context import get_actor
from .models import AuditEvent


AUDITED = (User, Role, UserProfile, Purchase, Sale, Expense, WagePayment, JournalEntry, StockMovement)


@receiver(pre_save)
def capture_before(sender, instance, **kwargs):
    if sender not in AUDITED or not instance.pk:
        return
    try:
        before = sender.objects.filter(pk=instance.pk).values().first()
        instance._audit_before = normalize(before) if before else None
    except Exception:
        pass


@receiver(post_save)
def write_audit(sender, instance, created, **kwargs):
    if sender not in AUDITED:
        return
    AuditEvent.objects.create(
        action="create" if created else "update",
        object_type=sender._meta.label,
        object_id=str(instance.pk),
        summary=f"{sender._meta.verbose_name} {instance.pk}",
        metadata={"before": getattr(instance, "_audit_before", None), "after": model_values(instance)},
        actor=get_actor(),
    )


@receiver(post_delete)
def write_delete_audit(sender, instance, **kwargs):
    if sender not in AUDITED:
        return
    AuditEvent.objects.create(
        action="delete",
        object_type=sender._meta.label,
        object_id=str(instance.pk),
        summary=f"{sender._meta.verbose_name} {instance.pk} deleted",
        metadata={"before": model_values(instance), "after": None},
        actor=get_actor(),
    )


def model_values(instance):
    values = {}
    for field in instance._meta.concrete_fields:
        if field.name in ("password", "token", "secret"):
            continue
        value = getattr(instance, field.name)
        if not isinstance(value, (str, int, float, bool, type(None), list, dict)):
            value = str(value)
        values[field.name] = value
    return values


def normalize(values):
    if not isinstance(values, dict):
        return values
    normalized = {}
    for key, value in values.items():
        if not isinstance(value, (str, int, float, bool, type(None), list, dict)):
            value = str(value)
        normalized[key] = value
    return normalized
