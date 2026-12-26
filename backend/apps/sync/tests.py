from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient


class SyncApiTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(username="sync", password="test", email="")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_duplicate_upload_returns_existing_result(self):
        payload = {
            "uuid": "tx-1",
            "idempotency_key": "idem-1",
            "device_uuid": "device-1",
            "transaction_type": "unsupported",
            "payload": {},
        }
        first = self.client.post("/api/sync/transactions/", payload, format="json")
        second = self.client.post("/api/sync/transactions/", payload, format="json")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.json()["status"], "conflict")
        self.assertEqual(second.json()["status"], "conflict")
