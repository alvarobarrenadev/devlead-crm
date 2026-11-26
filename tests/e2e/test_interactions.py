from datetime import timedelta

from django.utils import timezone
from playwright.sync_api import expect

from apps.core.tests.factories import make_client, make_interaction, make_sales

from .base import E2ETestCase
from .helpers import login, save_screenshot


class InteractionFlowTests(E2ETestCase):
    def test_sales_registers_interaction_and_timeline_updates(self):
        ana = make_sales("ana", first_name="Ana", last_name="Soler")
        bruno = make_sales("bruno", first_name="Bruno", last_name="Vega")
        target = make_client(ana, "Elena", "Ruiz")
        make_interaction(
            target,
            bruno,
            type="note",
            description="Nota heredada de Bruno.",
            occurred_at=timezone.now() - timedelta(days=3),
        )

        def scenario(page):
            login(page, self.live_server_url, "ana")
            page.goto(self.url(f"/clients/{target.pk}/"))
            expect(page.get_by_text("Sin contactar").first).to_be_visible()
            expect(page.get_by_role("link", name="Editar interacción", exact=False)).to_have_count(
                0
            )
            page.get_by_role("link", name="Registrar interacción").click()
            expect(page.get_by_label("Cliente")).to_have_value(str(target.pk))
            page.get_by_label("Tipo").select_option("meeting")
            page.get_by_label("Descripción").fill("Reunión de descubrimiento con el equipo.")
            page.get_by_role("button", name="Registrar interacción").click()
            expect(page.get_by_role("status")).to_contain_text("Interacción registrada.")
            expect(page.get_by_text("Reunión de descubrimiento con el equipo.")).to_be_visible()
            expect(page.get_by_text("Sin contactar")).to_have_count(0)
            save_screenshot("client-timeline-1440.png", page.screenshot(full_page=True))

        self.browse(scenario)
