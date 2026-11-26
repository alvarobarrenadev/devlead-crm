from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client as HttpClient
from django.test import TestCase
from django.urls import reverse

from apps.clients.models import Client
from apps.core.tests.factories import make_admin, make_client, make_company, make_sales

User = get_user_model()


def payload(**overrides):
    data = {
        "first_name": "Elena",
        "last_name": "Ruiz",
        "email": "elena@example.com",
        "phone": "",
        "position": "CTO",
        "company": "",
        "status": "new",
        "service": "web",
        "estimated_value": "1500,50",
        "notes": "",
    }
    data.update(overrides)
    return data


class ClientCreateTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.url = reverse("clients:create")

    def test_cli_01_sales_creates_self_assigned_and_cannot_choose_owner(self):
        self.client.force_login(self.ana)
        response = self.client.post(self.url, payload(assigned_to=self.bruno.pk))
        created = Client.objects.get()
        self.assertRedirects(
            response, reverse("clients:detail", args=[created.pk]), fetch_redirect_response=False
        )
        self.assertEqual(created.assigned_to, self.ana)
        self.assertNotContains(self.client.get(self.url), 'name="assigned_to"')

    def test_cli_01_admin_chooses_active_sales(self):
        self.client.force_login(self.admin)
        self.client.post(self.url, payload(assigned_to=self.bruno.pk))
        self.assertEqual(Client.objects.get().assigned_to, self.bruno)

    def test_cli_01_admin_cannot_assign_inactive_admin_or_missing_owner(self):
        inactive = make_sales("ines", is_active=False)
        self.client.force_login(self.admin)
        for owner in (inactive.pk, self.admin.pk, "", 999999):
            with self.subTest(owner=owner):
                response = self.client.post(self.url, payload(assigned_to=owner))
                self.assertEqual(response.status_code, 200)
        self.assertFalse(Client.objects.exists())

    def test_cli_02_company_optional_or_existing_and_unknown_rejected(self):
        company = make_company()
        self.client.force_login(self.ana)
        self.client.post(self.url, payload())
        self.client.post(self.url, payload(first_name="Con", company=company.pk))
        response = self.client.post(self.url, payload(first_name="Mal", company=999999))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Client.objects.count(), 2)
        self.assertEqual(Client.objects.get(first_name="Con").company, company)

    def test_cli_02_company_selector_exposes_only_id_and_name(self):
        make_company("Visible Name", sector="SecretoSector", email="secreto@example.com")
        self.client.force_login(self.ana)
        response = self.client.get(self.url)
        self.assertContains(response, "Visible Name")
        self.assertNotContains(response, "SecretoSector")
        self.assertNotContains(response, "secreto@example.com")

    def test_cli_03_decimal_values(self):
        self.client.force_login(self.ana)
        for value, expected in (("0", Decimal("0")), ("12,34", Decimal("12.34"))):
            with self.subTest(value=value):
                self.client.post(self.url, payload(first_name=f"V{value}", estimated_value=value))
                self.assertEqual(
                    Client.objects.get(first_name=f"V{value}").estimated_value, expected
                )
        for value in ("-1", "1,234", "10000000000,00", "abc"):
            with self.subTest(value=value):
                response = self.client.post(
                    self.url, payload(first_name="X", estimated_value=value)
                )
                self.assertEqual(response.status_code, 200)
        self.assertFalse(Client.objects.filter(first_name="X").exists())

    def test_cli_04_contact_rules(self):
        self.client.force_login(self.ana)
        response = self.client.post(self.url, payload(email="", phone=" "))
        self.assertContains(response, "Indica al menos un email o un teléfono.")
        response = self.client.post(self.url, payload(email="no-es-email"))
        self.assertEqual(response.status_code, 200)
        response = self.client.post(self.url, payload(first_name=" ", last_name=""))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Client.objects.exists())
        self.client.post(self.url, payload(email="", phone="+34 600 000 000"))
        self.assertEqual(Client.objects.get().email, "")

    def test_cli_06_creating_won_sets_closed_at(self):
        self.client.force_login(self.ana)
        self.client.post(self.url, payload(status="won"))
        self.assertIsNotNone(Client.objects.get().closed_at)

    def test_pip_01_invalid_status_rejected_by_form(self):
        self.client.force_login(self.ana)
        response = self.client.post(self.url, payload(status="archived"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Client.objects.exists())

    def test_cli_12_new_client_shows_not_contacted(self):
        self.client.force_login(self.ana)
        self.client.post(self.url, payload())
        response = self.client.get(reverse("clients:detail", args=[Client.objects.get().pk]))
        self.assertContains(response, "Sin contactar")

    def test_manipulated_closed_at_and_timestamps_ignored(self):
        self.client.force_login(self.ana)
        self.client.post(
            self.url, payload(closed_at="2020-01-01 10:00", created_at="2020-01-01 10:00")
        )
        created = Client.objects.get()
        self.assertIsNone(created.closed_at)
        self.assertEqual(created.created_at.year > 2020, True)


class ClientObjectPermissionTests(TestCase):
    """SEC-01 / IDOR: sales only reach their own clients; others get 404."""

    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.own = make_client(self.ana, "Propio", "Cliente")
        self.foreign = make_client(self.bruno, "Ajeno", "Cliente")

    def test_sec_01_foreign_client_is_404_on_every_route(self):
        self.client.force_login(self.ana)
        pk = self.foreign.pk
        for name in ("clients:detail", "clients:edit", "clients:delete"):
            for method in ("get", "post"):
                with self.subTest(name=name, method=method):
                    response = getattr(self.client, method)(reverse(name, args=[pk]), payload())
                    self.assertEqual(response.status_code, 404)
        self.foreign.refresh_from_db()
        self.assertEqual(self.foreign.first_name, "Ajeno")
        self.assertTrue(Client.objects.filter(pk=pk).exists())

    def test_list_only_shows_own_clients_for_sales(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:list"))
        self.assertContains(response, "Propio")
        self.assertNotContains(response, "Ajeno")

    def test_admin_sees_all(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("clients:list"))
        self.assertContains(response, "Propio")
        self.assertContains(response, "Ajeno")

    def test_sales_edit_cannot_change_owner(self):
        self.client.force_login(self.ana)
        self.client.post(
            reverse("clients:edit", args=[self.own.pk]),
            payload(first_name="Propio", assigned_to=self.bruno.pk),
        )
        self.own.refresh_from_db()
        self.assertEqual(self.own.assigned_to, self.ana)

    def test_owner_query_filter_ignored_for_sales(self):
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:list"), {"owner": self.bruno.pk})
        self.assertNotContains(response, "Ajeno")

    def test_inactive_user_session_has_no_access(self):
        self.client.force_login(self.ana)
        User.objects.filter(pk=self.ana.pk).update(is_active=False)
        response = self.client.get(reverse("clients:detail", args=[self.own.pk]))
        self.assertEqual(response.status_code, 302)

    def test_sec_03_client_data_escaped(self):
        evil = make_client(self.ana, "<script>x</script>", "Ruiz", notes="<img src=x onerror=1>")
        self.client.force_login(self.ana)
        response = self.client.get(reverse("clients:detail", args=[evil.pk]))
        self.assertNotContains(response, "<script>x</script>")
        self.assertNotContains(response, "<img src=x onerror=1>")


class ClientEditDeleteTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")
        self.client.force_login(self.ana)

    def test_pip_06_editing_notes_keeps_closed_at(self):
        won = make_client(self.ana, status="won")
        original = won.closed_at
        self.client.post(
            reverse("clients:edit", args=[won.pk]),
            payload(first_name=won.first_name, status="won", notes="Nueva nota"),
        )
        won.refresh_from_db()
        self.assertEqual(won.notes, "Nueva nota")
        self.assertEqual(won.closed_at, original)

    def test_pip_04_reopen_from_form_clears_closed_at(self):
        won = make_client(self.ana, status="won")
        self.client.post(reverse("clients:edit", args=[won.pk]), payload(status="negotiation"))
        won.refresh_from_db()
        self.assertIsNone(won.closed_at)

    def test_cli_11_get_delete_does_not_delete_post_does(self):
        company = make_company()
        target = make_client(self.ana, company=company)
        url = reverse("clients:delete", args=[target.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Client.objects.filter(pk=target.pk).exists())
        response = self.client.post(url)
        self.assertRedirects(response, reverse("clients:list"), fetch_redirect_response=False)
        self.assertFalse(Client.objects.filter(pk=target.pk).exists())
        company.refresh_from_db()
        self.ana.refresh_from_db()

    def test_cli_11_delete_requires_csrf(self):
        target = make_client(self.ana)
        client = HttpClient(enforce_csrf_checks=True)
        client.force_login(self.ana)
        response = client.post(reverse("clients:delete", args=[target.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Client.objects.filter(pk=target.pk).exists())
