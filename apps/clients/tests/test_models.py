from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from apps.clients.models import Client
from apps.clients.services import ClientRuleError, apply_status, resolve_closed_at
from apps.core.tests.factories import make_client, make_sales


class ClientConstraintTests(TestCase):
    def setUp(self):
        self.owner = make_sales()

    def create(self, **fields):
        data = {
            "first_name": "Elena",
            "last_name": "Ruiz",
            "email": "elena@example.com",
            "assigned_to": self.owner,
            "service": "web",
        }
        data.update(fields)
        with transaction.atomic():
            return Client.objects.create(**data)

    def test_cli_06_default_status_is_new_without_closed_at(self):
        client = self.create()
        self.assertEqual(client.status, Client.Status.NEW)
        self.assertIsNone(client.closed_at)

    def test_pip_01_invalid_status_rejected_by_database(self):
        with self.assertRaises(IntegrityError):
            self.create(status="archived")

    def test_invalid_service_rejected_by_database(self):
        with self.assertRaises(IntegrityError):
            self.create(service="blockchain")

    def test_closed_at_required_for_closed_and_forbidden_for_active(self):
        with self.assertRaises(IntegrityError):
            self.create(status="won", closed_at=None)
        with self.assertRaises(IntegrityError):
            self.create(status="negotiation", closed_at=timezone.now())

    def test_cli_04_email_or_phone_required_by_database(self):
        with self.assertRaises(IntegrityError):
            self.create(email="", phone="")

    def test_cli_03_negative_value_rejected_by_database(self):
        with self.assertRaises(IntegrityError):
            self.create(estimated_value=Decimal("-1.00"))

    def test_names_required_by_database(self):
        with self.assertRaises(IntegrityError):
            self.create(first_name="")

    def test_cli_05_email_is_not_unique(self):
        self.create(email="shared@example.com")
        self.create(email="shared@example.com", first_name="Otra")
        self.assertEqual(Client.objects.filter(email="shared@example.com").count(), 2)

    def test_owner_is_protected(self):
        from django.db.models import ProtectedError

        make_client(self.owner)
        with self.assertRaises(ProtectedError):
            self.owner.delete()


class ClosedAtRuleTests(TestCase):
    """PIP-02..06 through the single shared rule."""

    def setUp(self):
        self.now = timezone.now()
        self.earlier = self.now - timedelta(days=3)

    def test_pip_03_active_to_closed_sets_now(self):
        self.assertEqual(resolve_closed_at("new", None, "won", self.now), self.now)

    def test_cli_06_creating_closed_sets_now(self):
        self.assertEqual(resolve_closed_at(None, None, "lost", self.now), self.now)

    def test_pip_04_reopen_clears(self):
        self.assertIsNone(resolve_closed_at("won", self.earlier, "negotiation", self.now))

    def test_pip_05_won_lost_switch_sets_new_timestamp(self):
        self.assertEqual(resolve_closed_at("won", self.earlier, "lost", self.now), self.now)

    def test_pip_06_same_closed_status_keeps_timestamp(self):
        self.assertEqual(resolve_closed_at("won", self.earlier, "won", self.now), self.earlier)

    def test_active_to_active_stays_null(self):
        self.assertIsNone(resolve_closed_at("new", None, "proposal_sent", self.now))


class ApplyStatusServiceTests(TestCase):
    def setUp(self):
        self.owner = make_sales()
        self.client_obj = make_client(self.owner)

    def test_pip_02_free_transitions_including_skip_back_and_reopen(self):
        for status in ("won", "new", "proposal_sent", "lost", "contacted", "won"):
            with self.subTest(status=status):
                apply_status(self.client_obj, status)
                self.client_obj.refresh_from_db()
                self.assertEqual(self.client_obj.status, status)
                self.assertEqual(self.client_obj.closed_at is not None, status in ("won", "lost"))

    def test_pip_06_repeated_status_keeps_closed_at(self):
        apply_status(self.client_obj, "won")
        self.client_obj.refresh_from_db()
        first = self.client_obj.closed_at
        later = timezone.now() + timedelta(hours=2)
        with mock.patch("django.utils.timezone.now", return_value=later):
            apply_status(self.client_obj, "won")
        self.client_obj.refresh_from_db()
        self.assertEqual(self.client_obj.closed_at, first)

    def test_pip_05_switch_result_updates_timestamp(self):
        apply_status(self.client_obj, "won")
        later = timezone.now() + timedelta(hours=2)
        with mock.patch("django.utils.timezone.now", return_value=later):
            apply_status(self.client_obj, "lost")
        self.client_obj.refresh_from_db()
        self.assertEqual(self.client_obj.closed_at, later)

    def test_pip_01_invalid_status_rejected(self):
        with self.assertRaises(ClientRuleError):
            apply_status(self.client_obj, "archived")
        self.client_obj.refresh_from_db()
        self.assertEqual(self.client_obj.status, "new")
