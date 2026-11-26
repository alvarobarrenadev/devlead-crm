from playwright.sync_api import expect

from apps.companies.models import Company
from apps.core.tests.factories import PASSWORD, make_admin

from .base import E2ETestCase
from .helpers import save_screenshot


class CompanyAdminFlowTests(E2ETestCase):
    def setUp(self):
        make_admin("laura", first_name="Laura", last_name="Méndez")

    def test_admin_creates_searches_and_deletes_company(self):
        def scenario(page):
            page.goto(self.url("/login/"))
            page.get_by_label("Usuario").fill("laura")
            page.get_by_label("Contraseña", exact=True).fill(PASSWORD)
            page.get_by_role("button", name="Entrar").click()
            expect(page.get_by_role("heading", name="Dashboard", exact=True)).to_be_visible()
            page.get_by_role("link", name="Empresas", exact=True).click()
            expect(page.get_by_text("Todavía no hay empresas")).to_be_visible()

            page.goto(self.url("/profile/"))
            save_screenshot("profile-1440.png", page.screenshot(full_page=True))

            page.goto(self.url("/companies/new/"))
            page.get_by_label("Nombre").fill("Estudio Norte")
            page.get_by_label("Sector").fill("Arquitectura")
            page.get_by_label("Sitio web").fill("javascript:alert(1)")
            page.get_by_role("button", name="Crear empresa").click()
            expect(page.locator("#id_website_error")).to_be_visible()
            page.get_by_label("Sitio web").fill("https://norte.example.com")
            page.get_by_label("Descripción").fill("Estudio de arquitectura sostenible.")
            save_screenshot("company-form-1440.png", page.screenshot(full_page=True))
            page.get_by_role("button", name="Crear empresa").click()
            expect(page.get_by_role("heading", name="Estudio Norte").first).to_be_visible()
            save_screenshot("company-detail-1440.png", page.screenshot(full_page=True))

            page.get_by_role("link", name="Empresas").first.click()
            page.get_by_label("Buscar empresas").fill("norte")
            page.get_by_role("button", name="Filtrar").click()
            expect(page.get_by_role("link", name="Estudio Norte", exact=True)).to_be_visible()
            save_screenshot("company-list-1440.png", page.screenshot(full_page=True))

            page.get_by_role("link", name="Eliminar Estudio Norte").click()
            page.get_by_role("dialog").get_by_role("button", name="Eliminar").click()
            expect(page.get_by_role("status")).to_contain_text("eliminada")

        self.browse(scenario)
        self.assertFalse(Company.objects.exists())
