"""Reassignment (CLI-07/08/09), AUTH-12 and company integration (COM-05..09)."""

from datetime import timedelta
from decimal import Decimal

from django.test import Client as HttpClient
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.services import TeamRuleError, deactivate_user
from apps.clients.models import Client
from apps.clients.services import ClientRuleError, reassign_clients
from apps.core.tests.factories import make_admin, make_client, make_company, make_sales


class ReassignmentTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.target = make_client(self.ana, "Elena", "Ruiz")
        self.url = reverse("clients:assign", args=[self.target.pk])

    def test_cli_07_sales_cannot_reassign_by_direct_post(self):
        self.client.force_login(self.ana)
        response = self.client.post(self.url, {"assigned_to": self.bruno.pk})
        self.assertEqual(response.status_code, 403)
        self.target.refresh_from_db()
        self.assertEqual(self.target.assigned_to, self.ana)

    def test_cli_08_reassignment_revokes_access_immediately(self):
        self.client.force_login(self.admin)
        response = self.client.post(self.url, {"assigned_to": self.bruno.pk})
        self.assertRedirects(
            response,
            reverse("clients:detail", args=[self.target.pk]),
            fetch_redirect_response=False,
        )
        ana, bruno = HttpClient(), HttpClient()
        ana.force_login(self.ana)
        bruno.force_login(self.bruno)
        self.assertEqual(ana.get(reverse("clients:detail", args=[self.target.pk])).status_code, 404)
        self.assertEqual(list(ana.get(reverse("clients:list")).context["page_obj"]), [])
        self.assertEqual(
            bruno.get(reverse("clients:detail", args=[self.target.pk])).status_code, 200
        )

    def test_cli_07_reassign_only_to_active_sales(self):
        inactive = make_sales("ines", is_active=False)
        self.client.force_login(self.admin)
        for owner in (inactive.pk, self.admin.pk):
            with self.subTest(owner=owner):
                response = self.client.post(self.url, {"assigned_to": owner})
                self.assertEqual(response.status_code, 200)
        self.target.refresh_from_db()
        self.assertEqual(self.target.assigned_to, self.ana)

    def test_service_revalidates_owner_inside_transaction(self):
        inactive = make_sales("ines", is_active=False)
        with self.assertRaises(ClientRuleError):
            reassign_clients(actor=self.admin, clients=[self.target], new_owner=inactive)
        with self.assertRaises(ClientRuleError):
            reassign_clients(actor=self.ana, clients=[self.target], new_owner=self.bruno)

    def test_team_assign_moves_selected_clients_without_unassigning(self):
        other = make_client(self.bruno, "Otro", "Cliente")
        self.client.force_login(self.admin)
        url = reverse("accounts:team_assign", args=[self.ana.pk])
        response = self.client.post(url, {"clients": [other.pk]})
        self.assertRedirects(response, reverse("accounts:team_list"), fetch_redirect_response=False)
        other.refresh_from_db()
        self.target.refresh_from_db()
        self.assertEqual(other.assigned_to, self.ana)
        self.assertEqual(self.target.assigned_to, self.ana)

    def test_team_assign_only_for_active_sales_and_admin(self):
        self.client.force_login(self.ana)
        url = reverse("accounts:team_assign", args=[self.bruno.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(
            self.client.get(reverse("accounts:team_assign", args=[self.admin.pk])).status_code,
            404,
        )


class SalesDeactivationTests(TestCase):
    """AUTH-12 closes here (deferred from SPEC-003)."""

    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")

    def test_auth_12_sales_with_any_client_including_closed_cannot_be_deactivated(self):
        closed = make_client(self.ana, status="lost")
        with self.assertRaises(TeamRuleError):
            deactivate_user(actor=self.admin, target=self.ana)
        self.ana.refresh_from_db()
        self.assertTrue(self.ana.is_active)
        reassign_clients(actor=self.admin, clients=[closed], new_owner=self.bruno)
        deactivate_user(actor=self.admin, target=self.ana)
        self.ana.refresh_from_db()
        self.assertFalse(self.ana.is_active)

    def test_auth_12_sales_without_clients_can_be_deactivated_via_post(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("accounts:team_deactivate", args=[self.ana.pk]))
        self.ana.refresh_from_db()
        self.assertFalse(self.ana.is_active)

    def test_team_list_shows_portfolio_counts(self):
        make_client(self.ana, status="won")
        make_client(self.ana, "Activo", "Uno")
        self.client.force_login(self.admin)
        response = self.client.get(reverse("accounts:team_list"))
        members = {member.username: member for member in response.context["members"]}
        self.assertEqual(members["ana"].client_count, 2)
        self.assertEqual(members["ana"].active_count, 1)
        self.assertEqual(members["ana"].won_count, 1)


class CompanyScopeTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.shared = make_company("Compartida")
        self.exclusive_b = make_company("Solo Bruno")
        make_client(self.ana, "Alba", "A", company=self.shared, estimated_value=Decimal("100.10"))
        make_client(self.bruno, "Berta", "B", company=self.shared, estimated_value=Decimal("900"))
        make_client(self.bruno, "Bea", "B", company=self.exclusive_b)

    def test_com_05_sales_sees_only_linked_companies(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("companies:list"))
        self.assertContains(response, "Compartida")
        self.assertNotContains(response, "Solo Bruno")
        detail = self.client.get(reverse("companies:detail", args=[self.exclusive_b.pk]))
        self.assertEqual(detail.status_code, 404)

    def test_com_06_and_com_08_shared_company_shows_only_authorized_data(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("companies:detail", args=[self.shared.pk]))
        self.assertContains(response, "Alba")
        self.assertNotContains(response, "Berta")
        self.assertEqual(response.context["client_count"], 1)
        self.assertEqual(response.context["total_value"], Decimal("100.10"))
        listing = self.client.get(reverse("companies:list"))
        row = listing.context["page_obj"].object_list[0]
        self.assertEqual(row.client_count, 1)

    def test_admin_sees_full_aggregates(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("companies:detail", args=[self.shared.pk]))
        self.assertEqual(response.context["client_count"], 2)
        self.assertEqual(response.context["total_value"], Decimal("1000.10"))

    def test_com_07_company_with_clients_cannot_be_deleted_until_unlinked(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("companies:delete", args=[self.exclusive_b.pk]))
        self.assertRedirects(
            response,
            reverse("companies:detail", args=[self.exclusive_b.pk]),
            fetch_redirect_response=False,
        )
        self.assertTrue(type(self.exclusive_b).objects.filter(pk=self.exclusive_b.pk).exists())
        Client.objects.filter(company=self.exclusive_b).update(company=None)
        self.client.post(reverse("companies:delete", args=[self.exclusive_b.pk]))
        self.assertFalse(type(self.exclusive_b).objects.filter(pk=self.exclusive_b.pk).exists())

    def test_com_09_sort_by_client_count_with_pk_tiebreak(self):
        self.client.force_login(self.admin)
        make_company("Vacía")
        response = self.client.get(reverse("companies:list"), {"sort": "-clients"})
        names = [company.name for company in response.context["page_obj"].object_list]
        self.assertEqual(names, ["Compartida", "Solo Bruno", "Vacía"])

    def test_com_03_changing_one_client_company_does_not_affect_others(self):
        alba = Client.objects.get(first_name="Alba")
        alba.company = None
        alba.save()
        self.assertEqual(Client.objects.filter(company=self.shared).count(), 1)


class ClientListingTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.client.force_login(self.admin)
        self.url = reverse("clients:list")

    def names(self, response):
        return [c.first_name for c in response.context["page_obj"].object_list]

    def test_cli_14_paginates_8_and_default_created_desc(self):
        base = timezone.now()
        for index in range(9):
            created = make_client(self.ana, f"C{index}", "X")
            Client.objects.filter(pk=created.pk).update(created_at=base - timedelta(days=index))
        first = self.client.get(self.url)
        self.assertEqual(self.names(first), [f"C{i}" for i in range(8)])
        self.assertEqual(self.names(self.client.get(self.url, {"page": 2})), ["C8"])

    def test_cli_14_sort_by_value_both_directions_and_invalid_default(self):
        make_client(self.ana, "Barato", "X", estimated_value=Decimal("10"))
        make_client(self.ana, "Caro", "X", estimated_value=Decimal("999"))
        self.assertEqual(
            self.names(self.client.get(self.url, {"sort": "value"})), ["Barato", "Caro"]
        )
        self.assertEqual(
            self.names(self.client.get(self.url, {"sort": "-value"})), ["Caro", "Barato"]
        )
        self.assertEqual(
            self.names(self.client.get(self.url, {"sort": "assigned_to__password"})),
            ["Caro", "Barato"],
        )

    def test_cli_13_search_name_fullname_email_company_case_insensitive(self):
        company = make_company("Panadería Sol")
        make_client(self.ana, "Lucía", "Martín", email="lucia@correo.es")
        make_client(self.ana, "Pablo", "Gómez", email="pablo@example.com", company=company)
        cases = {
            "lucía martín": ["Lucía"],
            "MARTÍN": ["Lucía"],
            "correo.es": ["Lucía"],
            "PANADERÍA": ["Pablo"],
            "sol": ["Pablo"],
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(self.names(self.client.get(self.url, {"q": query})), expected)

    def test_cli_13_filters_intersect_and_owner_filter_admin_only(self):
        make_client(self.ana, "Ana1", "X", status="won")
        make_client(self.bruno, "Bru1", "X", status="won")
        make_client(self.bruno, "Bru2", "X", status="new")
        response = self.client.get(self.url, {"status": "won", "owner": self.bruno.pk})
        self.assertEqual(self.names(response), ["Bru1"])
        response = self.client.get(self.url, {"status": "nonsense", "owner": "abc"})
        self.assertEqual(len(self.names(response)), 3)

    def test_cli_13_sales_search_stays_in_scope(self):
        make_client(self.bruno, "Secreto", "B")
        self.client.force_login(self.ana)
        self.assertEqual(self.names(self.client.get(self.url, {"q": "secreto"})), [])

    def test_empty_states_differ(self):
        self.assertContains(self.client.get(self.url), "Todavía no hay clientes")
        make_client(self.ana)
        self.assertContains(self.client.get(self.url, {"q": "zzz"}), "No hay resultados")
