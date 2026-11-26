from django.conf import settings
from django.contrib.auth.decorators import login_not_required
from django.contrib.staticfiles import finders
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.template import Context, Template, TemplateSyntaxError
from django.template.loader import render_to_string
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import path


@login_not_required
def raise_permission_denied(request):
    raise PermissionDenied


@login_not_required
def raise_server_error(request):
    raise RuntimeError("secret-internal-detail")


@login_not_required
def ok(request):
    return HttpResponse("ok")


urlpatterns = [
    path("forbidden/", raise_permission_denied),
    path("boom/", raise_server_error),
    path("ok/", ok),
]

handler403 = "apps.core.views.permission_denied"
handler404 = "apps.core.views.page_not_found"
handler500 = "apps.core.views.server_error"


class SettingsTests(SimpleTestCase):
    def test_fnd_05_locale_and_timezone(self):
        self.assertEqual(settings.LANGUAGE_CODE, "es-es")
        self.assertEqual(settings.TIME_ZONE, "Europe/Madrid")
        self.assertTrue(settings.USE_TZ)

    def test_fnd_05_security_middleware_enabled(self):
        for middleware in (
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.middleware.clickjacking.XFrameOptionsMiddleware",
            "django.middleware.security.SecurityMiddleware",
        ):
            self.assertIn(middleware, settings.MIDDLEWARE)

    def test_fnd_05_secret_key_is_not_the_insecure_template_key(self):
        self.assertFalse(settings.SECRET_KEY.startswith("django-insecure-jx6"))

    def test_technical_admin_is_not_installed(self):
        self.assertNotIn("django.contrib.admin", settings.INSTALLED_APPS)


@override_settings(ROOT_URLCONF="apps.core.tests.test_foundation", DEBUG=False)
class ErrorPagesTests(TestCase):
    def test_fnd_03_404_page_in_spanish_without_debug_details(self):
        response = self.client.get("/does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Página no encontrada", status_code=404)
        self.assertNotContains(response, "Traceback", status_code=404)
        self.assertContains(response, "css/main.css", status_code=404)

    def test_fnd_03_403_page(self):
        response = self.client.get("/forbidden/")
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "Acceso denegado", status_code=403)

    def test_fnd_03_500_page_hides_internal_details(self):
        self.client.raise_request_exception = False
        response = self.client.get("/boom/")
        self.assertEqual(response.status_code, 500)
        self.assertContains(response, "Algo ha salido mal", status_code=500)
        self.assertNotContains(response, "secret-internal-detail", status_code=500)
        self.assertNotContains(response, "RuntimeError", status_code=500)


class LayoutTests(TestCase):
    def test_fnd_03_base_layout_renders_shell_and_local_assets(self):
        request = RequestFactory().get("/")
        request.resolver_match = None
        html = render_to_string("base.html", request=request)
        self.assertIn('lang="es"', html)
        self.assertIn("/static/css/main.css", html)
        self.assertIn("/static/js/app.js", html)
        self.assertIn('id="sidebar"', html)
        self.assertIn("Saltar al contenido", html)
        self.assertNotIn("unpkg.com", html)
        self.assertNotIn("fonts.googleapis.com", html)

    def test_icon_tag_uses_local_sprite_and_is_decorative(self):
        html = Template('{% load ui %}{% icon "users" %}').render(Context())
        self.assertIn("/static/vendor/lucide/sprite.svg#users", html)
        self.assertIn('aria-hidden="true"', html)

    def test_icon_tag_with_label_is_accessible(self):
        html = Template('{% load ui %}{% icon "x" label="Cerrar" %}').render(Context())
        self.assertIn('role="img"', html)
        self.assertIn('aria-label="Cerrar"', html)

    def test_icon_tag_rejects_unsafe_names(self):
        with self.assertRaises(TemplateSyntaxError):
            Template('{% load ui %}{% icon "x\\" onload=\\"alert(1)" %}').render(Context())

    def test_avatar_initials_are_escaped(self):
        html = render_to_string("components/avatar.html", {"name": "<script> Ruiz"})
        self.assertIn("&lt;R", html)
        self.assertNotIn("<script>", html)

    def test_status_badge_component(self):
        html = render_to_string(
            "components/status_badge.html", {"status": "won", "label": "Ganado"}
        )
        self.assertIn("badge--won", html)
        self.assertIn("Ganado", html)


class StaticFilesTests(SimpleTestCase):
    def test_fnd_04_local_static_resources_are_discoverable(self):
        for path_ in (
            "css/main.css",
            "css/base/variables.css",
            "js/app.js",
            "vendor/chartjs/chart.umd.min.js",
            "vendor/lucide/sprite.svg",
            "fonts/inter/InterVariable.woff2",
            "images/favicon.svg",
        ):
            with self.subTest(path=path_):
                self.assertIsNotNone(finders.find(path_))

    def test_fnd_04_design_and_docs_are_not_static(self):
        self.assertIsNone(finders.find("DevLead CRM.dc.html"))
        self.assertIsNone(finders.find("docs/security.md"))

    def test_fnd_04_main_css_imports_existing_modules(self):
        main = finders.find("css/main.css")
        with open(main, encoding="utf-8") as handle:
            imports = [line.split('"')[1] for line in handle if line.startswith("@import")]
        self.assertTrue(imports)
        for relative in imports:
            with self.subTest(module=relative):
                self.assertIsNotNone(finders.find(f"css/{relative}"))
