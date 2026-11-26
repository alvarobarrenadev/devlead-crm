"""SEC-10: login rate limiting per username."""

import time
from datetime import timedelta
from unittest import mock

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.accounts import throttle
from apps.core.tests.factories import PASSWORD, make_sales

WRONG_PASSWORD = "incorrecta"  # noqa: S105 - test value
THROTTLED = "Demasiados intentos fallidos. Espera unos minutos y vuelve a intentarlo."


@override_settings(LOGIN_FAILURE_LIMIT=3, LOGIN_BLOCK_SECONDS=900)
class LoginThrottleTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.user = make_sales("laura")
        self.url = reverse("accounts:login")
        patcher = mock.patch.object(throttle.logger, "warning")
        self.log_warning = patcher.start()
        self.addCleanup(patcher.stop)

    def attempt(self, username="laura", password=WRONG_PASSWORD):
        return self.client.post(self.url, {"username": username, "password": password})

    def test_sec_10_failures_below_limit_keep_generic_error(self):
        for _ in range(2):
            response = self.attempt()
        self.assertContains(response, "Usuario o contraseña incorrectos.")
        self.assertEqual(self.attempt(password=PASSWORD).status_code, 302)

    def test_sec_10_blocks_after_limit_even_with_correct_password(self):
        for _ in range(3):
            self.attempt()
        response = self.attempt(password=PASSWORD)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, THROTTLED)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_sec_10_block_is_case_insensitive_and_ignores_spaces(self):
        for username in ("laura", "LAURA", "  Laura "):
            self.attempt(username=username)
        self.assertContains(self.attempt(username="lAuRa", password=PASSWORD), THROTTLED)

    def test_sec_10_unknown_usernames_are_throttled_too(self):
        for _ in range(3):
            self.attempt(username="nadie")
        self.assertContains(self.attempt(username="nadie"), THROTTLED)

    def test_sec_10_other_accounts_are_not_affected(self):
        make_sales("carlos")
        for _ in range(3):
            self.attempt()
        self.assertEqual(self.attempt(username="carlos", password=PASSWORD).status_code, 302)

    def test_sec_10_successful_login_resets_the_counter(self):
        for _ in range(2):
            self.attempt()
        self.assertEqual(self.attempt(password=PASSWORD).status_code, 302)
        self.client.logout()
        for _ in range(2):
            self.attempt()
        self.assertEqual(self.attempt(password=PASSWORD).status_code, 302)

    def test_sec_10_block_expires_after_configured_window(self):
        for _ in range(3):
            self.attempt()
        self.assertTrue(throttle.is_blocked("laura"))
        # Move both clocks used by the cache backends (in-memory and database).
        with (
            mock.patch(
                "django.core.cache.backends.locmem.time.time", return_value=time.time() + 901
            ),
            mock.patch(
                "django.core.cache.backends.db.tz_now",
                return_value=timezone.now() + timedelta(seconds=901),
            ),
        ):
            self.assertFalse(throttle.is_blocked("laura"))

    def test_sec_10_block_is_logged_once_without_the_username(self):
        for _ in range(5):
            self.attempt()
        self.log_warning.assert_called_once()
        self.assertNotIn("laura", str(self.log_warning.call_args))

    def test_sec_10_cache_key_does_not_contain_the_username(self):
        key = throttle.cache_key("laura@example.com")
        self.assertNotIn("laura", key)
        self.assertEqual(key, throttle.cache_key("  LAURA@example.com "))
