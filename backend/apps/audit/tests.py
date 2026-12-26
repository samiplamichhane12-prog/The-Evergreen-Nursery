from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import AuditEvent


class AuditTrailTests(TestCase):
    def test_user_creation_creates_audit_event(self):
        user = get_user_model().objects.create_user(username="audited", password="test")
        self.assertTrue(AuditEvent.objects.filter(object_type="accounts.User", object_id=str(user.id)).exists())
