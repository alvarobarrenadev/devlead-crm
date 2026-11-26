from datetime import timedelta

from django.db import IntegrityError, transaction
from django.test import Client as HttpClient
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.clients.models import Client
from apps.clients.scopes import with_last_contact
from apps.clients.services import reassign_clients
from apps.core.tests.factories import (
    make_admin,
    make_client,
    make_interaction,
    make_sales,
)
from apps.interactions.models import Interaction


def local_input(dt):
    return timezone.localtime(dt).strftime("%Y-%m-%dT%H:%M")


class InteractionModelTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")
        self.client_obj = make_client(self.ana)

    def test_invalid_type_and_empty_description_rejected_by_database(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_interaction(self.client_obj, self.ana, type="sms")
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_interaction(self.client_obj, self.ana, description="")

    def test_cli_10_deleting_client_cascades_interactions_and_keeps_users(self):
        make_interaction(self.client_obj, self.ana)
        self.client_obj.delete()
        self.assertFalse(Interaction.objects.exists())
        self.ana.refresh_from_db()

    def test_author_is_protected(self):
        from django.db.models import ProtectedError

        make_interaction(self.client_obj, self.ana)
        Client.objects.all().update()
        with self.assertRaises(ProtectedError):
            self.ana.delete()


class InteractionCreateTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.own = make_client(self.ana, "Propio", "Cliente", status="negotiation")
        self.foreign = make_client(self.bruno, "Ajeno", "Cliente")
        self.url = reverse("interactions:create")
        self.client.force_login(self.ana)

    def post(self, **overrides):
        data = {
            "client": self.own.pk,
            "type": "call",
            "occurred_at": local_input(timezone.now() - timedelta(minutes=5)),
            "description": "Llamada de presentación.",
        }
        data.update(overrides)
        return self.client.post(self.url, data)

    def test_int_02_author_is_current_user_and_redirects_to_client(self):
        response = self.post(created_by=self.bruno.pk)
        self.assertRedirects(
            response, reverse("clients:detail", args=[self.own.pk]), fetch_redirect_response=False
        )
        interaction = Interaction.objects.get()
        self.assertEqual(interaction.created_by, self.ana)
        self.assertEqual(interaction.client, self.own)

    def test_int_01_foreign_or_missing_client_creates_nothing(self):
        for client_id in (self.foreign.pk, 999999, ""):
            with self.subTest(client=client_id):
                response = self.post(client=client_id)
                self.assertEqual(response.status_code, 200)
        self.assertFalse(Interaction.objects.exists())

    def test_int_01_selector_only_lists_authorized_clients(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Propio Cliente")
        self.assertNotContains(response, "Ajeno Cliente")

    def test_client_preselected_from_query_only_if_visible(self):
        response = self.client.get(self.url, {"client": self.own.pk})
        self.assertEqual(response.context["form"].initial.get("client"), self.own.pk)
        response = self.client.get(self.url, {"client": self.foreign.pk})
        self.assertIsNone(response.context["form"].initial.get("client"))

    def test_int_03_blank_description_and_invalid_type_rejected(self):
        self.assertEqual(self.post(description="   ").status_code, 200)
        self.assertEqual(self.post(type="sms").status_code, 200)
        self.assertFalse(Interaction.objects.exists())

    def test_int_04_future_rejected_present_and_past_accepted_in_madrid_time(self):
        future = timezone.now() + timedelta(minutes=10)
        response = self.post(occurred_at=local_input(future))
        self.assertContains(response, "no puede ser futura")
        self.assertFalse(Interaction.objects.exists())
        self.post(occurred_at=local_input(timezone.now()))
        self.post(occurred_at="2026-01-15T09:30", description="Pasada")
        self.assertEqual(Interaction.objects.count(), 2)
        past = Interaction.objects.get(description="Pasada")
        local = timezone.localtime(past.occurred_at)
        self.assertEqual((local.hour, local.minute), (9, 30))
        self.assertEqual(str(local.tzinfo), "Europe/Madrid")

    def test_int_13_registering_interaction_keeps_status(self):
        self.post()
        self.own.refresh_from_db()
        self.assertEqual(self.own.status, "negotiation")

    def test_admin_can_register_for_any_client(self):
        self.client.force_login(self.admin)
        self.post(client=self.foreign.pk)
        self.assertEqual(Interaction.objects.get().created_by, self.admin)


class InteractionAuthorshipTests(TestCase):
    """INT-06/07/08, CLI-08/09: authorship permissions after reassignment."""

    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.target = make_client(self.ana, "Elena", "Ruiz")
        self.by_ana = make_interaction(self.target, self.ana, description="Nota de Ana")

    def edit(self, http, interaction, **data):
        payload = {
            "type": "email",
            "occurred_at": local_input(timezone.now() - timedelta(hours=1)),
            "description": "Editada",
        }
        payload.update(data)
        return http.post(reverse("interactions:edit", args=[interaction.pk]), payload)

    def test_int_06_author_edits_own_interaction_without_changing_client_or_author(self):
        other = make_client(self.ana, "Otro", "Cliente")
        self.client.force_login(self.ana)
        self.edit(self.client, self.by_ana, client=other.pk, created_by=self.bruno.pk)
        self.by_ana.refresh_from_db()
        self.assertEqual(self.by_ana.description, "Editada")
        self.assertEqual(self.by_ana.client, self.target)
        self.assertEqual(self.by_ana.created_by, self.ana)

    def test_cli_08_cli_09_int_06_int_08_after_reassignment(self):
        reassign_clients(actor=self.admin, clients=[self.target], new_owner=self.bruno)
        ana, bruno = HttpClient(), HttpClient()
        ana.force_login(self.ana)
        bruno.force_login(self.bruno)

        # A loses access to the client and its interactions (404, not 403).
        self.assertEqual(self.edit(ana, self.by_ana).status_code, 404)
        delete_url = reverse("interactions:delete", args=[self.by_ana.pk])
        self.assertEqual(ana.post(delete_url).status_code, 404)

        # B reads A's history but cannot modify it (403).
        detail = bruno.get(reverse("clients:detail", args=[self.target.pk]))
        self.assertContains(detail, "Nota de Ana")
        self.assertEqual(self.edit(bruno, self.by_ana).status_code, 403)
        self.assertEqual(bruno.post(delete_url).status_code, 403)
        self.by_ana.refresh_from_db()
        self.assertEqual(self.by_ana.created_by, self.ana)
        self.assertEqual(self.by_ana.description, "Nota de Ana")

    def test_int_07_admin_edits_and_deletes_any_interaction_keeping_author(self):
        self.client.force_login(self.admin)
        self.edit(self.client, self.by_ana)
        self.by_ana.refresh_from_db()
        self.assertEqual(self.by_ana.description, "Editada")
        self.assertEqual(self.by_ana.created_by, self.ana)
        self.client.post(reverse("interactions:delete", args=[self.by_ana.pk]))
        self.assertFalse(Interaction.objects.exists())

    def test_cli_11_get_delete_does_not_delete_and_csrf_required(self):
        self.client.force_login(self.ana)
        url = reverse("interactions:delete", args=[self.by_ana.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Interaction.objects.exists())
        csrf_client = HttpClient(enforce_csrf_checks=True)
        csrf_client.force_login(self.ana)
        self.assertEqual(csrf_client.post(url).status_code, 403)
        self.assertTrue(Interaction.objects.exists())

    def test_future_date_rejected_on_edit(self):
        self.client.force_login(self.ana)
        response = self.edit(
            self.client, self.by_ana, occurred_at=local_input(timezone.now() + timedelta(days=1))
        )
        self.assertEqual(response.status_code, 200)
        self.by_ana.refresh_from_db()
        self.assertEqual(self.by_ana.description, "Nota de Ana")


class LastContactTests(TestCase):
    """INT-05, INT-09..11, CLI-12, CLI-14 (last contact sort)."""

    def setUp(self):
        self.ana = make_sales("ana")
        self.target = make_client(self.ana)
        self.now = timezone.now()

    def last_contact(self):
        return with_last_contact(Client.objects.filter(pk=self.target.pk)).get().last_contact

    def test_int_11_no_interactions_or_only_notes_is_not_contacted(self):
        self.assertIsNone(self.last_contact())
        make_interaction(self.target, self.ana, type="note")
        self.assertIsNone(self.last_contact())
        self.client.force_login(self.ana)
        self.assertContains(
            self.client.get(reverse("clients:detail", args=[self.target.pk])), "Sin contactar"
        )

    def test_int_09_int_10_max_of_contact_types_recalculated_on_edit_and_delete(self):
        old = make_interaction(self.target, self.ana, occurred_at=self.now - timedelta(days=5))
        latest = make_interaction(
            self.target, self.ana, type="meeting", occurred_at=self.now - timedelta(days=1)
        )
        make_interaction(self.target, self.ana, type="note", occurred_at=self.now)
        self.assertEqual(self.last_contact(), latest.occurred_at)
        latest.occurred_at = self.now - timedelta(days=10)
        latest.save()
        self.assertEqual(self.last_contact(), old.occurred_at)
        old.delete()
        self.assertEqual(self.last_contact(), latest.occurred_at)

    def test_int_10_does_not_use_created_at(self):
        retro = make_interaction(self.target, self.ana, occurred_at=self.now - timedelta(days=30))
        self.assertEqual(self.last_contact(), retro.occurred_at)

    def test_int_05_timeline_order_by_occurred_at_desc_then_pk(self):
        first = make_interaction(self.target, self.ana, description="A", occurred_at=self.now)
        make_interaction(
            self.target, self.ana, description="Retro", occurred_at=self.now - timedelta(days=3)
        )
        tie = make_interaction(self.target, self.ana, description="B", occurred_at=self.now)
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:detail", args=[self.target.pk]))
        descriptions = [i.description for i in response.context["interactions"]]
        self.assertEqual(descriptions, ["B", "A", "Retro"])
        self.assertGreater(tie.pk, first.pk)

    def test_cli_14_sort_by_last_contact_nulls_last_both_directions(self):
        recent = make_client(self.ana, "Reciente", "X")
        older = make_client(self.ana, "Antiguo", "X")
        make_interaction(recent, self.ana, occurred_at=self.now - timedelta(days=1))
        make_interaction(older, self.ana, occurred_at=self.now - timedelta(days=9))
        self.client.force_login(self.ana)
        url = reverse("clients:list")

        def names(sort):
            page = self.client.get(url, {"sort": sort}).context["page_obj"]
            return [c.first_name for c in page.object_list]

        self.assertEqual(names("-last_contact"), ["Reciente", "Antiguo", "Elena"])
        self.assertEqual(names("last_contact"), ["Antiguo", "Reciente", "Elena"])

    def test_list_shows_last_contact_date(self):
        make_interaction(self.target, self.ana, occurred_at=self.now - timedelta(days=2))
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:list"))
        expected = timezone.localtime(self.now - timedelta(days=2)).strftime("%d/%m/%Y")
        self.assertContains(response, expected)


class CompanyActivityTests(TestCase):
    def test_com_06_company_activity_only_shows_authorized_interactions(self):
        from apps.core.tests.factories import make_company

        ana, bruno = make_sales("ana"), make_sales("bruno")
        company = make_company("Compartida")
        mine = make_client(ana, "Alba", "A", company=company)
        theirs = make_client(bruno, "Berta", "B", company=company)
        make_interaction(mine, ana, description="Actividad de Alba")
        make_interaction(theirs, bruno, description="Actividad secreta de Berta")
        self.client.force_login(ana)
        response = self.client.get(reverse("companies:detail", args=[company.pk]))
        self.assertContains(response, "Actividad de Alba")
        self.assertNotContains(response, "Actividad secreta de Berta")
