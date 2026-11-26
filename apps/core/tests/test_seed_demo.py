"""VAL-01: seed_demo is local-only, idempotent and coherent."""

from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.clients.models import Client
from apps.clients.scopes import with_last_contact
from apps.companies.models import Company
from apps.followups.models import FollowUp
from apps.interactions.models import Interaction

User = get_user_model()
DEMO_PASSWORD = "Demo-Local-2026!"


def seed(**options):
    out = StringIO()
    call_command("seed_demo", password=DEMO_PASSWORD, stdout=out, **options)
    return out.getvalue()


@override_settings(DEBUG=True)
class SeedDemoTests(TestCase):
    def counts(self):
        return (
            User.objects.count(),
            Company.objects.count(),
            Client.objects.count(),
            Interaction.objects.count(),
            FollowUp.objects.count(),
        )

    def test_val_01_expected_volumes_and_second_run_does_not_duplicate(self):
        seed()
        self.assertEqual(self.counts(), (4, 7, 16, 28, 15))
        output = seed()
        self.assertEqual(self.counts(), (4, 7, 16, 28, 15))
        self.assertIn("0 clientes", output)

    def test_val_01_integrity_rules(self):
        seed()
        david = User.objects.get(username="david")
        self.assertFalse(david.is_active)
        self.assertFalse(Client.objects.filter(assigned_to__is_active=False).exists())
        self.assertTrue(Interaction.objects.filter(created_by=david).exists())
        self.assertTrue(User.objects.get(username="laura").is_admin)
        self.assertTrue(User.objects.get(username="carlos").check_password(DEMO_PASSWORD))
        now = timezone.now()
        self.assertFalse(Interaction.objects.filter(occurred_at__gt=now).exists())
        for client in Client.objects.all():
            self.assertEqual(client.closed_at is not None, client.is_closed)
        self.assertFalse(
            FollowUp.objects.filter(status="completed", completed_at__isnull=True).exists()
        )
        for followup in FollowUp.objects.exclude(source_interaction=None):
            self.assertEqual(followup.source_interaction.client_id, followup.client_id)
        self.assertEqual(FollowUp.objects.filter(status="pending").count(), 12)
        self.assertTrue(all(c.email.endswith(".example") for c in Client.objects.all()))

    def test_val_01_dates_are_relative_to_today(self):
        seed()
        today = timezone.localdate()
        # Prototype: Paula Vidal's follow-up is due one day after the reference day.
        paula = FollowUp.objects.get(client__first_name="Paula")
        self.assertEqual((paula.due_date - today).days, 1)
        elena = with_last_contact(Client.objects.filter(first_name="Elena")).get()
        self.assertEqual((today - timezone.localtime(elena.last_contact).date()).days, 7)

    def test_val_01_aborts_on_collision_without_partial_changes(self):
        User.objects.create_user(
            username="marta", email="otra@example.com", first_name="Otra", last_name="Persona"
        )
        with self.assertRaises(CommandError):
            seed()
        self.assertEqual(self.counts(), (1, 0, 0, 0, 0))

    def test_val_01_keeps_user_changes_on_second_run(self):
        seed()
        Client.objects.filter(first_name="Elena").update(notes="Editado por el usuario")
        seed()
        self.assertEqual(Client.objects.get(first_name="Elena").notes, "Editado por el usuario")

    @override_settings(DEBUG=False)
    def test_guard_refuses_without_debug(self):
        with self.assertRaises(CommandError):
            seed()
        self.assertEqual(User.objects.count(), 0)

    def test_password_required_and_validated(self):
        with self.assertRaises(CommandError):
            call_command("seed_demo", stdout=StringIO())
        with self.assertRaises(CommandError):
            call_command("seed_demo", password="123", stdout=StringIO())
