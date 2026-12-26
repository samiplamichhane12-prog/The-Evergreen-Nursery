from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ProductVariant, StockRecord


@receiver(post_save, sender=ProductVariant)
def create_stock_record(sender, instance, created, **kwargs):
    if created:
        StockRecord.objects.create(variant=instance)
