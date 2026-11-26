from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

User = get_user_model()


def make_user(username="laura", email="laura@example.com", **extra):
    extra.setdefault("first_name", "Laura")
    extra.setdefault("last_name", "Méndez")
    return User.objects.create_user(username, email, "S3gura-Clave-2026", **extra)


class UserModelTests(TestCase):
    def test_fnd_02_auth_user_model_is_custom(self):
        self.assertEqual(User._meta.label, "accounts.User")

    def test_default_role_is_sales(self):
        user = make_user()
        self.assertEqual(user.role, User.Role.SALES)
        self.assertTrue(user.is_sales)
        self.assertFalse(user.is_admin)

    def test_auth_05_password_is_hashed(self):
        user = make_user()
        self.assertNotEqual(user.password, "S3gura-Clave-2026")
        self.assertTrue(user.check_password("S3gura-Clave-2026"))

    def test_manager_normalizes_email_and_username(self):
        user = make_user(username="  carlos ", email="  Carlos@Example.COM ")
        self.assertEqual(user.username, "carlos")
        self.assertEqual(user.email, "carlos@example.com")

    def test_auth_04_manager_requires_email_and_names(self):
        with self.assertRaises(ValueError):
            make_user(email="")
        with self.assertRaises(ValueError):
            make_user(first_name="  ")
        with self.assertRaises(ValueError):
            make_user(last_name="")

    def test_auth_04_username_unique_case_insensitive_constraint(self):
        make_user(username="laura")
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create(
                username="LAURA", email="otra@example.com", first_name="A", last_name="B"
            )

    def test_auth_04_email_unique_case_insensitive_constraint(self):
        make_user(email="laura@example.com")
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create(
                username="otra", email="LAURA@example.com", first_name="A", last_name="B"
            )

    def test_auth_04_email_not_empty_constraint(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create(username="sinemail", email="", first_name="A", last_name="B")

    def test_invalid_role_rejected_by_database(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create(
                username="x", email="x@example.com", first_name="A", last_name="B", role="boss"
            )

    def test_create_superuser_bootstraps_business_admin(self):
        admin = User.objects.create_superuser(
            "admin", "admin@example.com", "S3gura-Clave-2026", first_name="Ana", last_name="Admin"
        )
        self.assertEqual(admin.role, User.Role.ADMIN)
        self.assertTrue(admin.is_admin)

    def test_create_superuser_rejects_sales_role(self):
        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                "admin",
                "admin@example.com",
                "S3gura-Clave-2026",
                first_name="Ana",
                last_name="Admin",
                role=User.Role.SALES,
            )

    def test_staff_flag_without_admin_role_is_not_business_admin(self):
        user = make_user(is_staff=True)
        self.assertFalse(user.is_admin)

    def test_inactive_admin_is_not_business_admin(self):
        user = make_user(role=User.Role.ADMIN, is_active=False)
        self.assertFalse(user.is_admin)

    def test_full_name_and_initials(self):
        user = make_user(first_name="Laura", last_name="Méndez Ruiz")
        self.assertEqual(user.get_full_name(), "Laura Méndez Ruiz")
        self.assertEqual(user.initials, "LM")
