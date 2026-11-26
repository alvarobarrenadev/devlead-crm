from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.core.tests.factories import PASSWORD, make_admin, make_sales

User = get_user_model()


class LoginTests(TestCase):
    def setUp(self):
        self.user = make_sales("laura")
        self.url = reverse("accounts:login")

    def test_auth_02_valid_credentials_log_in(self):
        response = self.client.post(self.url, {"username": "laura", "password": PASSWORD})
        self.assertRedirects(response, reverse("dashboard:index"), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_auth_02_username_is_case_insensitive(self):
        response = self.client.post(self.url, {"username": "  LAURA ", "password": PASSWORD})
        self.assertEqual(response.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

    def test_auth_02_invalid_credentials_show_generic_error(self):
        for username, password in (("laura", "incorrecta"), ("nadie", PASSWORD)):
            with self.subTest(username=username):
                response = self.client.post(self.url, {"username": username, "password": password})
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Usuario o contraseña incorrectos.")
                self.assertNotIn("_auth_user_id", self.client.session)

    def test_auth_06_inactive_user_cannot_log_in_and_gets_generic_error(self):
        self.user.is_active = False
        self.user.save()
        response = self.client.post(self.url, {"username": "laura", "password": PASSWORD})
        self.assertContains(response, "Usuario o contraseña incorrectos.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_auth_06_existing_session_ends_when_account_is_deactivated(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 200)
        User.objects.filter(pk=self.user.pk).update(is_active=False)
        response = self.client.get(reverse("accounts:profile"))
        self.assertRedirects(
            response,
            f"{self.url}?next={reverse('accounts:profile')}",
            fetch_redirect_response=False,
        )

    def test_sec_06_safe_next_is_followed(self):
        response = self.client.post(
            f"{self.url}?next=/profile/", {"username": "laura", "password": PASSWORD}
        )
        self.assertRedirects(response, "/profile/", fetch_redirect_response=False)

    def test_sec_06_external_next_is_ignored(self):
        response = self.client.post(
            f"{self.url}?next=https://evil.example.com/",
            {"username": "laura", "password": PASSWORD},
        )
        self.assertRedirects(response, reverse("dashboard:index"), fetch_redirect_response=False)

    def test_authenticated_user_visiting_login_is_redirected(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)

    def test_login_page_has_no_registration_recovery_or_demo_links(self):
        response = self.client.get(self.url)
        content = response.content.decode().lower()
        for forbidden in ("registr", "olvidado", "recuperar", "demo", "modo demo"):
            self.assertNotIn(forbidden, content)
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_login_is_csrf_protected(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(self.url, {"username": "laura", "password": PASSWORD})
        self.assertEqual(response.status_code, 403)


class RegistrationTests(TestCase):
    def test_auth_01_no_public_registration_route(self):
        for path in ("/register/", "/signup/", "/accounts/register/", "/accounts/signup/"):
            with self.subTest(path=path):
                response = self.client.post(
                    path,
                    {
                        "username": "intruso",
                        "password1": PASSWORD,
                        "password2": PASSWORD,
                        "email": "i@example.com",
                    },
                )
                self.assertIn(response.status_code, (302, 404))
        self.assertFalse(User.objects.filter(username="intruso").exists())


class AnonymousAccessTests(TestCase):
    def test_auth_07_protected_get_and_post_redirect_to_login(self):
        login = reverse("accounts:login")
        for name in ("dashboard:index", "accounts:profile", "accounts:password_change"):
            url = reverse(name)
            for method in ("get", "post"):
                with self.subTest(url=url, method=method):
                    response = getattr(self.client, method)(url)
                    self.assertRedirects(
                        response, f"{login}?next={url}", fetch_redirect_response=False
                    )


class LogoutTests(TestCase):
    def setUp(self):
        self.user = make_admin()
        self.url = reverse("accounts:logout")

    def test_auth_09_get_does_not_log_out(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

    def test_auth_09_post_logs_out(self):
        self.client.force_login(self.user)
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("accounts:login"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_auth_09_post_without_csrf_is_rejected(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        response = client.post(self.url)
        self.assertEqual(response.status_code, 403)
        self.assertIn("_auth_user_id", client.session)
