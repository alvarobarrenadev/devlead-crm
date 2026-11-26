from django.contrib.auth import get_user_model
from playwright.sync_api import expect

from apps.core.tests.factories import PASSWORD, make_admin

from .base import E2ETestCase
from .test_auth import save_screenshot

User = get_user_model()


class TeamManagementFlowTests(E2ETestCase):
    def setUp(self):
        make_admin("laura", first_name="Laura", last_name="Méndez")
        make_admin("sergio", first_name="Sergio", last_name="Vidal")

    def login(self, page, username):
        page.goto(self.url("/login/"))
        page.get_by_label("Usuario").fill(username)
        page.get_by_label("Contraseña", exact=True).fill(PASSWORD)
        page.get_by_role("button", name="Entrar").click()

    def test_admin_creates_account_and_deactivates_admin_with_dialog(self):
        def scenario(page):
            self.login(page, "laura")
            page.get_by_role("link", name="Equipo comercial").click()
            page.get_by_role("link", name="Nuevo usuario").click()
            page.get_by_label("Nombre").fill("Marta")
            page.get_by_label("Apellidos").fill("Gil")
            page.get_by_label("Email").fill("marta@example.com")
            page.locator("#id_username").fill("marta")
            page.get_by_label("Rol").select_option("sales")
            page.get_by_label("Contraseña inicial").fill("Marta-Clave-Segura-1")
            page.get_by_label("Confirmar contraseña").fill("Marta-Clave-Segura-1")
            save_screenshot("team-form-1440.png", page.screenshot(full_page=True))
            page.get_by_role("button", name="Crear usuario").click()
            expect(page.get_by_role("status")).to_contain_text("Cuenta de Marta Gil creada.")
            expect(page.get_by_role("cell", name="marta", exact=True)).to_be_visible()

            page.get_by_role("link", name="Desactivar a Sergio Vidal").click()
            dialog = page.get_by_role("dialog")
            expect(dialog).to_be_visible()
            expect(dialog.get_by_role("heading")).to_have_text("¿Desactivar a Sergio Vidal?")
            expect(dialog.locator("[data-confirm-warning]")).to_be_hidden()
            page.keyboard.press("Escape")
            expect(dialog).to_be_hidden()

            page.get_by_role("link", name="Desactivar a Sergio Vidal").click()
            save_screenshot("team-dialog-1440.png", page.screenshot())
            dialog.get_by_role("button", name="Desactivar").click()
            expect(page.get_by_role("status")).to_contain_text("desactivada")
            save_screenshot("team-list-1440.png", page.screenshot())

        self.browse(scenario)
        self.assertTrue(User.objects.filter(username="marta", role="sales").exists())
        self.assertFalse(User.objects.get(username="sergio").is_active)
