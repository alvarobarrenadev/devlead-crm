from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from apps.accounts.permissions import admin_required
from apps.core.tests.factories import make_admin, make_sales


@admin_required
def admin_view(request):
    return HttpResponse("ok")


class AdminRequiredTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def call(self, user):
        request = self.factory.get("/team/")
        request.user = user
        return admin_view(request)

    def test_anonymous_redirects_to_login(self):
        response = self.call(AnonymousUser())
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/?next=/team/", response["Location"])

    def test_sales_gets_403(self):
        with self.assertRaises(PermissionDenied):
            self.call(make_sales())

    def test_staff_without_admin_role_gets_403(self):
        with self.assertRaises(PermissionDenied):
            self.call(make_sales("staffer", is_staff=True, is_superuser=True))

    def test_active_admin_passes(self):
        self.assertEqual(self.call(make_admin()).status_code, 200)
