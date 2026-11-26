from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from playwright.sync_api import expect

from apps.core.tests.factories import (
    PASSWORD,
    make_admin,
    make_client,
    make_company,
    make_followup,
    make_interaction,
    make_sales,
)

from .base import E2ETestCase
from .helpers import login, save_screenshot

WIDTHS = (1440, 1280, 768, 390)


class ResponsiveTests(E2ETestCase):
    def setUp(self):
        self.admin = make_admin("laura", first_name="Laura", last_name="Méndez")
        self.ana = make_sales("ana", first_name="Ana", last_name="Soler")
        company = make_company("Estudio Norte")
        self.target = make_client(
            self.ana,
            "Elena",
            "Ruiz-Fernández de la Vega",
            company=company,
            estimated_value=Decimal("125000.50"),
            notes="Nota larga " * 30,
        )
        make_interaction(self.target, self.ana, occurred_at=timezone.now() - timedelta(hours=2))
        make_followup(self.target, due_date=timezone.localdate())
        for index in range(9):
            make_client(self.ana, f"Cliente{index}", "Apellido", status="negotiation")

    def test_e2e_10_mobile_menu_detail_form_and_pipeline(self):
        def scenario(page):
            page.set_viewport_size({"width": 390, "height": 844})
            login(page, self.live_server_url, "ana")
            page.get_by_role("button", name="Abrir menú").click()
            page.get_by_role("link", name="Clientes", exact=True).click()
            page.get_by_label("Buscar clientes").fill("elena")
            page.get_by_role("button", name="Filtrar").click()
            page.get_by_role("link", name="Elena Ruiz-Fernández de la Vega", exact=True).click()
            expect(page.get_by_role("heading", name="Próximo seguimiento")).to_be_visible()
            self.assert_no_overflow(page)
            page.get_by_role("link", name="Editar").first.click()
            page.get_by_label("Cargo").fill("CTO")
            self.assert_no_overflow(page)
            page.get_by_role("button", name="Guardar cambios").click()
            expect(page.get_by_text("CTO").first).to_be_visible()
            page.goto(self.url("/clients/pipeline/"))
            page.get_by_label("Estado de Elena Ruiz-Fernández de la Vega").select_option("won")
            expect(page.get_by_role("status")).to_contain_text("Ganado")
            self.assert_no_overflow(page)
            save_screenshot("pipeline-mobile-390.png", page.screenshot())

        self.browse(scenario)

    def test_val_03_main_pages_have_no_global_overflow(self):
        pages_for = {
            "ana": [
                "/",
                "/clients/",
                f"/clients/{self.target.pk}/",
                "/clients/new/",
                "/clients/pipeline/",
                "/followups/",
                "/interactions/new/",
                "/analytics/",
                "/companies/",
                "/profile/",
            ],
            "laura": ["/team/", "/team/new/", "/analytics/?period=year", "/companies/new/"],
        }

        def scenario(page):
            for username, paths in pages_for.items():
                page.context.clear_cookies()
                login(page, self.live_server_url, username)
                for width in WIDTHS:
                    page.set_viewport_size({"width": width, "height": 900})
                    for path in paths:
                        response = page.goto(self.url(path))
                        assert response.status == 200, (path, response.status)
                        self.assert_no_overflow(page, f"{path} @ {width}")

        self.browse(scenario)

    def assert_no_overflow(self, page, where=""):
        width = page.evaluate("document.documentElement.clientWidth")
        scroll = page.evaluate("document.documentElement.scrollWidth")
        assert scroll <= width, f"Desbordamiento horizontal {scroll}>{width} en {where or page.url}"


class KeyboardTests(E2ETestCase):
    def test_val_03_keyboard_login_skip_link_and_status_change(self):
        ana = make_sales("ana", first_name="Ana", last_name="Soler")
        target = make_client(ana, "Elena", "Ruiz")

        def scenario(page):
            page.goto(self.url("/login/"))
            page.get_by_label("Usuario").focus()
            page.keyboard.type("ana")
            page.keyboard.press("Tab")
            page.keyboard.type(PASSWORD)
            page.keyboard.press("Enter")
            expect(page.get_by_role("heading", name="Dashboard", exact=True)).to_be_visible()

            page.goto(self.url("/clients/pipeline/"))
            page.keyboard.press("Tab")
            skip = page.get_by_role("link", name="Saltar al contenido")
            expect(skip).to_be_focused()
            page.keyboard.press("Enter")
            select = page.get_by_label("Estado de Elena Ruiz")
            select.focus()
            expect(select).to_be_focused()
            select.select_option("contacted")
            expect(page.get_by_role("status")).to_contain_text("Contactado")

        self.browse(scenario)
        target.refresh_from_db()
        assert target.status == "contacted"
