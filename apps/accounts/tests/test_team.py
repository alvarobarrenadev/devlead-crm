from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.accounts.services import TeamRuleError, deactivate_user
from apps.core.tests.factories import PASSWORD, make_admin, make_sales

User = get_user_model()

NEW_PASSWORD = "Nueva-Clave-Equipo-31"


def create_payload(**overrides):
    data = {
        "username": "marta",
        "first_name": "Marta",
        "last_name": "Gil",
        "email": "marta@example.com",
        "role": "sales",
        "password1": NEW_PASSWORD,
        "password2": NEW_PASSWORD,
    }
    data.update(overrides)
    return data


class TeamAccessTests(TestCase):
    """AUTH-03: only an active business admin manages accounts."""

    def setUp(self):
        self.admin = make_admin()
        self.sales = make_sales("carlos")

    def team_urls(self):
        pk = self.sales.pk
        return [
            reverse("accounts:team_list"),
            reverse("accounts:team_create"),
            reverse("accounts:team_edit", args=[pk]),
            reverse("accounts:team_reset_password", args=[pk]),
            reverse("accounts:team_activate", args=[pk]),
            reverse("accounts:team_deactivate", args=[pk]),
        ]

    def test_auth_03_sales_gets_403_on_every_team_route_get_and_post(self):
        self.client.force_login(self.sales)
        for url in self.team_urls():
            for method in ("get", "post"):
                with self.subTest(url=url, method=method):
                    response = getattr(self.client, method)(url, create_payload())
                    self.assertEqual(response.status_code, 403)
        self.assertFalse(User.objects.filter(username="marta").exists())

    def test_staff_or_superuser_without_admin_role_gets_403(self):
        staff = make_sales("staff", is_staff=True, is_superuser=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(reverse("accounts:team_list")).status_code, 403)

    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(reverse("accounts:team_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

    def test_admin_sees_team_list(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("accounts:team_list"))
        self.assertContains(response, "Carlos")
        self.assertContains(response, "Equipo comercial")

    def test_team_nav_link_only_for_admin(self):
        self.client.force_login(self.sales)
        response = self.client.get(reverse("accounts:profile"))
        self.assertNotContains(response, reverse("accounts:team_list"))
        self.client.force_login(self.admin)
        response = self.client.get(reverse("accounts:profile"))
        self.assertContains(response, reverse("accounts:team_list"))


class TeamCreateTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.client.force_login(self.admin)
        self.url = reverse("accounts:team_create")

    def test_auth_03_admin_creates_account_with_valid_role_and_hashed_password(self):
        response = self.client.post(self.url, create_payload(email=" Marta@Example.COM "))
        self.assertRedirects(response, reverse("accounts:team_list"), fetch_redirect_response=False)
        user = User.objects.get(username="marta")
        self.assertEqual(user.role, User.Role.SALES)
        self.assertEqual(user.email, "marta@example.com")
        self.assertTrue(user.check_password(NEW_PASSWORD))
        self.assertNotIn(NEW_PASSWORD, user.password)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_auth_03_admin_can_create_another_admin(self):
        self.client.post(self.url, create_payload(role="admin"))
        self.assertEqual(User.objects.get(username="marta").role, User.Role.ADMIN)

    def test_invalid_role_is_rejected(self):
        response = self.client.post(self.url, create_payload(role="boss"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="marta").exists())

    def test_staff_flags_cannot_be_set_from_form(self):
        self.client.post(self.url, create_payload(is_staff="on", is_superuser="on"))
        user = User.objects.get(username="marta")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_auth_04_duplicate_username_and_email_case_insensitive(self):
        make_sales("marta", email="otra@example.com")
        response = self.client.post(self.url, create_payload(username="MARTA"))
        self.assertEqual(response.status_code, 200)
        make_sales("pedro", email="pedro@example.com")
        response = self.client.post(
            self.url, create_payload(username="nueva", email="PEDRO@example.com")
        )
        self.assertContains(response, "Ya existe un usuario con ese email.")
        self.assertEqual(User.objects.filter(email__iexact="pedro@example.com").count(), 1)

    def test_auth_04_required_names_and_email(self):
        response = self.client.post(
            self.url, create_payload(first_name=" ", last_name="", email="")
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="marta").exists())

    def test_auth_05_weak_or_mismatched_password_rejected_and_not_echoed(self):
        response = self.client.post(self.url, create_payload(password1="1234", password2="1234"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="marta").exists())
        response = self.client.post(self.url, create_payload(password2="Distinta-Clave-99"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, NEW_PASSWORD)
        self.assertFalse(User.objects.filter(username="marta").exists())


class TeamEditTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.sales = make_sales("carlos", first_name="Carlos")
        self.client.force_login(self.admin)
        self.url = reverse("accounts:team_edit", args=[self.sales.pk])

    def post(self, **overrides):
        data = {
            "username": "carlos",
            "first_name": "Carlos",
            "last_name": "Ruiz",
            "email": "carlos@example.com",
        }
        data.update(overrides)
        return self.client.post(self.url, data)

    def test_admin_edits_account_data(self):
        response = self.post(last_name="Ruiz Soto", username="carlos.ruiz")
        self.assertRedirects(response, reverse("accounts:team_list"), fetch_redirect_response=False)
        self.sales.refresh_from_db()
        self.assertEqual(self.sales.last_name, "Ruiz Soto")
        self.assertEqual(self.sales.username, "carlos.ruiz")

    def test_auth_13_role_cannot_be_changed_from_edit(self):
        self.post(role="admin", is_staff="on", is_superuser="on", is_active="")
        self.sales.refresh_from_db()
        self.assertEqual(self.sales.role, User.Role.SALES)
        self.assertFalse(self.sales.is_staff)
        self.assertTrue(self.sales.is_active)

    def test_edit_form_has_no_role_field(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'name="role"')

    def test_auth_04_username_duplicate_case_insensitive_on_edit(self):
        make_sales("marta")
        response = self.post(username="MARTA")
        self.assertEqual(response.status_code, 200)
        self.sales.refresh_from_db()
        self.assertEqual(self.sales.username, "carlos")

    def test_unknown_user_returns_404(self):
        response = self.client.get(reverse("accounts:team_edit", args=[99999]))
        self.assertEqual(response.status_code, 404)


class TeamResetPasswordTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.sales = make_sales("carlos")
        self.client.force_login(self.admin)
        self.url = reverse("accounts:team_reset_password", args=[self.sales.pk])

    def test_auth_13_reset_sets_new_password_and_invalidates_existing_sessions(self):
        victim = Client()
        victim.force_login(self.sales)
        self.assertEqual(victim.get(reverse("accounts:profile")).status_code, 200)

        response = self.client.post(
            self.url, {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD}
        )
        self.assertRedirects(response, reverse("accounts:team_list"), fetch_redirect_response=False)
        self.sales.refresh_from_db()
        self.assertTrue(self.sales.check_password(NEW_PASSWORD))
        response = victim.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

    def test_auth_05_reset_rejects_weak_password(self):
        response = self.client.post(self.url, {"new_password1": "abc", "new_password2": "abc"})
        self.assertEqual(response.status_code, 200)
        self.sales.refresh_from_db()
        self.assertTrue(self.sales.check_password(PASSWORD))

    def test_admin_resetting_own_password_keeps_session(self):
        url = reverse("accounts:team_reset_password", args=[self.admin.pk])
        self.client.post(url, {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD})
        self.assertEqual(self.client.get(reverse("accounts:team_list")).status_code, 200)


class TeamActivationTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.client.force_login(self.admin)

    def deactivate(self, user):
        return self.client.post(reverse("accounts:team_deactivate", args=[user.pk]))

    def test_auth_10_admin_cannot_deactivate_self(self):
        make_admin("segundo")
        response = self.deactivate(self.admin)
        self.assertRedirects(response, reverse("accounts:team_list"), fetch_redirect_response=False)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_auth_11_last_active_admin_cannot_be_deactivated(self):
        # Through the UI the requester is always another active admin, so the rule is
        # enforced (and tested) in the service, which also guards concurrent requests.
        other = make_admin("segundo")
        self.deactivate(other)
        other.refresh_from_db()
        self.assertFalse(other.is_active)
        with self.assertRaises(TeamRuleError):
            deactivate_user(actor=other, target=self.admin)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
        self.assertEqual(User.objects.filter(role="admin", is_active=True).count(), 1)

    def test_auth_10_and_11_two_admins_cannot_leave_zero(self):
        only_other = make_admin("segundo")
        self.client.force_login(only_other)
        self.deactivate(self.admin)
        self.admin.refresh_from_db()
        self.assertFalse(self.admin.is_active)
        response = self.deactivate(only_other)
        self.assertEqual(response.status_code, 302)
        only_other.refresh_from_db()
        self.assertTrue(only_other.is_active)

    def test_admin_deactivation_ends_their_session(self):
        other = make_admin("segundo")
        other_client = Client()
        other_client.force_login(other)
        self.deactivate(other)
        response = other_client.get(reverse("accounts:team_list"))
        self.assertEqual(response.status_code, 302)

    def test_auth_12_sales_with_clients_cannot_be_deactivated(self):
        from apps.core.tests.factories import make_client

        sales = make_sales("carlos")
        make_client(sales)
        response = self.deactivate(sales)
        self.assertRedirects(response, reverse("accounts:team_list"), fetch_redirect_response=False)
        sales.refresh_from_db()
        self.assertTrue(sales.is_active)

    def test_auth_13_reactivation(self):
        sales = make_sales("carlos", is_active=False)
        self.client.post(reverse("accounts:team_activate", args=[sales.pk]))
        sales.refresh_from_db()
        self.assertTrue(sales.is_active)

    def test_get_on_activation_routes_does_not_mutate(self):
        other = make_admin("segundo")
        inactive = make_sales("pedro", is_active=False)
        self.client.get(reverse("accounts:team_deactivate", args=[other.pk]))
        self.client.get(reverse("accounts:team_activate", args=[inactive.pk]))
        other.refresh_from_db()
        inactive.refresh_from_db()
        self.assertTrue(other.is_active)
        self.assertFalse(inactive.is_active)

    def test_activation_post_requires_csrf(self):
        other = make_admin("segundo")
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        response = client.post(reverse("accounts:team_deactivate", args=[other.pk]))
        self.assertEqual(response.status_code, 403)
        other.refresh_from_db()
        self.assertTrue(other.is_active)

    def test_auth_13_no_delete_or_role_change_routes(self):
        sales = make_sales("carlos")
        for path in (
            f"/team/{sales.pk}/delete/",
            f"/team/{sales.pk}/role/",
            f"/team/{sales.pk}/promote/",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.client.post(path).status_code, 404)
        self.assertTrue(User.objects.filter(pk=sales.pk).exists())
