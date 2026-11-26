import os
import re

from playwright.sync_api import expect

from apps.core.tests.factories import PASSWORD, make_sales

from .base import E2ETestCase


def save_screenshot(name, data):
    directory = os.environ.get("E2E_SCREENSHOTS")
    if directory:
        with open(os.path.join(directory, name), "wb") as handle:
            handle.write(data)


class LoginLogoutFlowTests(E2ETestCase):
    """E2E-01: login/logout, generic error and redirections."""

    def setUp(self):
        make_sales("laura", first_name="Laura", last_name="Méndez")

    def test_e2e_01_login_and_logout(self):
        login_url = self.url("/login/")

        def scenario(page):
            page.goto(self.url("/profile/"))
            expect(page).to_have_url(re.compile(r"/login/\?next=/profile/$"))
            save_screenshot("login-1440.png", page.screenshot())

            page.get_by_label("Usuario").fill("laura")
            page.get_by_label("Contraseña", exact=True).fill("incorrecta")
            page.get_by_role("button", name="Entrar").click()
            expect(page.get_by_role("alert")).to_have_text("Usuario o contraseña incorrectos.")

            password = page.get_by_label("Contraseña", exact=True)
            page.get_by_label("Usuario").fill("LAURA")
            password.fill(PASSWORD)
            page.get_by_role("button", name="Mostrar contraseña").click()
            expect(password).to_have_attribute("type", "text")
            page.get_by_role("button", name="Ocultar contraseña").click()
            expect(password).to_have_attribute("type", "password")
            page.get_by_role("button", name="Entrar").click()

            expect(page).to_have_url(self.url("/profile/"))
            expect(page.get_by_role("heading", name="Configuración y perfil")).to_be_visible()
            expect(page.get_by_text("Laura Méndez").first).to_be_visible()
            save_screenshot("profile-1440.png", page.screenshot(full_page=True))

            page.locator(".sidebar").get_by_role("button", name="Cerrar sesión").click()
            expect(page).to_have_url(login_url)
            page.goto(self.url("/profile/"))
            expect(page).to_have_url(re.compile(r"/login/"))

        self.browse(scenario)

    def test_e2e_10_login_is_single_column_on_mobile(self):
        def scenario(page):
            page.goto(self.url("/login/"))
            expect(page.locator(".login__brand")).to_be_hidden()
            expect(page.get_by_role("heading", name="Iniciar sesión")).to_be_visible()
            no_overflow = page.evaluate(
                "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
            )
            save_screenshot("login-390.png", page.screenshot())
            return no_overflow

        self.assertTrue(self.browse(scenario, viewport={"width": 390, "height": 844}))
