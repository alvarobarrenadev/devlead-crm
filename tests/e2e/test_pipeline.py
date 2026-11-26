from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from playwright.sync_api import expect

from apps.clients.models import Client
from apps.core.tests.factories import make_client, make_company, make_followup, make_sales

from .base import E2ETestCase
from .helpers import login, save_screenshot


class PipelineFlowTests(E2ETestCase):
    def test_e2e_06_status_change_from_pipeline(self):
        ana = make_sales("ana", first_name="Ana", last_name="Soler")
        company = make_company("Estudio Norte")
        target = make_client(
            ana, "Elena", "Ruiz", company=company, estimated_value=Decimal("12500.50")
        )
        make_client(ana, "Pablo", "Gómez", status="negotiation", estimated_value=Decimal("3000"))
        make_followup(target, due_date=timezone.localdate())
        make_followup(
            make_client(ana, "Marta", "Vidal", status="contacted"),
            due_date=timezone.localdate() - timedelta(days=2),
        )

        def scenario(page):
            login(page, self.live_server_url, "ana")
            page.get_by_role("link", name="Pipeline comercial").click()
            new_column = page.get_by_role("listitem").filter(
                has=page.get_by_role("heading", name="Nuevo contacto")
            )
            won_column = page.get_by_role("listitem").filter(
                has=page.get_by_role("heading", name="Ganado")
            )
            expect(new_column).to_contain_text("12.500,50 €")
            expect(new_column).to_contain_text(f"Próx.: {timezone.localdate():%d/%m/%Y}")
            expect(won_column).to_contain_text("Sin oportunidades")
            expect(page.get_by_role("button", name="Cambiar")).to_have_count(0)
            save_screenshot("pipeline-1440.png", page.screenshot(full_page=True))

            page.get_by_label("Estado de Elena Ruiz").select_option("won")
            expect(page.get_by_role("status")).to_contain_text("Elena Ruiz: Ganado.")
            expect(won_column).to_contain_text("Elena Ruiz")
            expect(won_column).to_contain_text("12.500,50 €")
            expect(new_column).to_contain_text("Sin oportunidades")

            page.get_by_role("link", name="Elena Ruiz", exact=True).click()
            expect(page.get_by_text("cerrado el")).to_be_visible()
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(self.url("/clients/pipeline/"))
            save_screenshot("pipeline-390.png", page.screenshot())

        self.browse(scenario)
        target.refresh_from_db()
        self.assertEqual(target.status, Client.Status.WON)
        self.assertIsNotNone(target.closed_at)
