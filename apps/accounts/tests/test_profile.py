from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.core.tests.factories import PASSWORD, make_admin, make_sales

User = get_user_model()

NEW_PASSWORD = "Otra-Clave-Robusta-77"


class ProfileTests(TestCase):
    def setUp(self):
        self.user = make_sales("laura", first_name="Laura", last_name="Méndez")
        self.other = make_sales("carlos")
        self.client.force_login(self.user)
        self.url = reverse("accounts:profile")

    def post_profile(self, **overrides):
        data = {"first_name": "Laura", "last_name": "Méndez", "email": "laura@example.com"}
        data.update(overrides)
        return self.client.post(self.url, data)

    def test_profile_shows_current_data_with_readonly_role_and_username(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'value="Laura"')
        self.assertContains(response, "laura@example.com")
        self.assertContains(response, "Comercial")
        self.assertNotContains(response, 'name="role"')
        self.assertNotContains(response, 'name="username"')

    def test_auth_08_updates_own_names_and_normalized_email(self):
        response = self.post_profile(
            first_name=" Laura María ", last_name="Méndez", email=" Laura.M@Example.COM "
        )
        self.assertRedirects(response, self.url, fetch_redirect_response=False)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Laura María")
        self.assertEqual(self.user.email, "laura.m@example.com")

    def test_auth_08_manipulated_post_cannot_change_role_username_or_other_user(self):
        self.post_profile(role="admin", username="hacker", id=self.other.pk, pk=self.other.pk)
        self.user.refresh_from_db()
        self.other.refresh_from_db()
        self.assertEqual(self.user.role, User.Role.SALES)
        self.assertEqual(self.user.username, "laura")
        self.assertEqual(self.other.first_name, "Carlos")

    def test_auth_04_email_duplicate_case_insensitive_is_rejected(self):
        response = self.post_profile(email="CARLOS@example.com")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ya existe un usuario con ese email.")
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "laura@example.com")

    def test_auth_04_required_fields(self):
        response = self.post_profile(first_name="  ", last_name="", email="")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-invalid="true"', count=3)

    def test_admin_can_manage_own_profile(self):
        admin = make_admin()
        self.client.force_login(admin)
        response = self.client.get(self.url)
        self.assertContains(response, "Administrador")


class PasswordChangeTests(TestCase):
    def setUp(self):
        self.user = make_sales("laura")
        self.client.force_login(self.user)
        self.url = reverse("accounts:password_change")

    def test_auth_05_password_change_hashes_and_keeps_session(self):
        response = self.client.post(
            self.url,
            {
                "old_password": PASSWORD,
                "new_password1": NEW_PASSWORD,
                "new_password2": NEW_PASSWORD,
            },
        )
        self.assertRedirects(response, reverse("accounts:profile"), fetch_redirect_response=False)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertNotIn(NEW_PASSWORD, self.user.password)
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 200)

    def test_auth_05_weak_password_is_rejected(self):
        response = self.client.post(
            self.url,
            {"old_password": PASSWORD, "new_password1": "12345678", "new_password2": "12345678"},
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_wrong_old_password_is_rejected_without_echoing_passwords(self):
        response = self.client.post(
            self.url,
            {
                "old_password": "incorrecta",
                "new_password1": NEW_PASSWORD,
                "new_password2": NEW_PASSWORD,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, NEW_PASSWORD)
        self.assertNotContains(response, 'incorrecta"')

    def test_get_password_change_redirects_to_profile(self):
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse("accounts:profile"), fetch_redirect_response=False)
