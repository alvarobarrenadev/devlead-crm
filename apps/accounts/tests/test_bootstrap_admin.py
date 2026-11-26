"""bootstrap_admin: first administrator for a fresh deployment (deployment.md)."""

import os
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from apps.core.tests.factories import make_admin, make_sales

User = get_user_model()

ENV = {
    "DJANGO_ADMIN_USERNAME": "Alvaro",
    "DJANGO_ADMIN_EMAIL": "Alvaro@Example.com",
    "DJANGO_ADMIN_PASSWORD": "Render-Admin-2026!",
    "DJANGO_ADMIN_FIRST_NAME": "Álvaro",
    "DJANGO_ADMIN_LAST_NAME": "Barrena",
}


def run(env):
    out = StringIO()
    with mock.patch.dict(os.environ, env, clear=False):
        for key in set(ENV) - set(env):
            os.environ.pop(key, None)
        call_command("bootstrap_admin", stdout=out)
    return out.getvalue()


class BootstrapAdminTests(TestCase):
    def test_creates_admin_with_role_hashed_password_and_normalized_email(self):
        output = run(ENV)
        user = User.objects.get(username="Alvaro")
        self.assertEqual(user.role, User.Role.ADMIN)
        self.assertEqual(user.email, "alvaro@example.com")
        self.assertTrue(user.is_active)
        self.assertTrue(user.check_password(ENV["DJANGO_ADMIN_PASSWORD"]))
        self.assertNotIn(ENV["DJANGO_ADMIN_PASSWORD"], output)
        self.assertIn("Administrador creado", output)

    def test_skips_without_password_and_creates_nothing(self):
        output = run({k: v for k, v in ENV.items() if k != "DJANGO_ADMIN_PASSWORD"})
        self.assertIn("omitido", output)
        self.assertFalse(User.objects.exists())

    def test_is_idempotent_and_never_touches_an_existing_admin(self):
        existing = make_admin("jefa")
        password_hash = existing.password
        output = run(ENV)
        self.assertIn("ya existe", output)
        self.assertEqual(User.objects.count(), 1)
        existing.refresh_from_db()
        self.assertEqual(existing.password, password_hash)

    def test_second_run_after_creation_does_nothing(self):
        run(ENV)
        run({**ENV, "DJANGO_ADMIN_PASSWORD": "Otra-Clave-2026!"})
        self.assertEqual(User.objects.count(), 1)
        user = User.objects.get()
        self.assertTrue(user.check_password(ENV["DJANGO_ADMIN_PASSWORD"]))

    def test_weak_password_is_rejected(self):
        with self.assertRaisesMessage(CommandError, "contraseña"):
            run({**ENV, "DJANGO_ADMIN_PASSWORD": "12345678"})
        self.assertFalse(User.objects.exists())

    def test_missing_fields_are_rejected(self):
        with self.assertRaisesMessage(CommandError, "DJANGO_ADMIN_EMAIL"):
            run({k: v for k, v in ENV.items() if k != "DJANGO_ADMIN_EMAIL"})
        self.assertFalse(User.objects.exists())

    def test_collision_with_existing_sales_user_aborts_without_changes(self):
        sales = make_sales("alvaro")
        with self.assertRaisesMessage(CommandError, "Ya existe"):
            run(ENV)
        sales.refresh_from_db()
        self.assertEqual(sales.role, User.Role.SALES)
        self.assertEqual(User.objects.count(), 1)
