from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from playwright.sync_api import expect

from apps.core.tests.factories import make_client, make_followup, make_interaction, make_sales

from .base import E2ETestCase
from .helpers import login, save_screenshot


class DashboardTests(E2ETestCase):
    def test_dashboard_renders_scoped_metrics_chart_and_followups(self):
        ana = make_sales("ana", first_name="Ana", last_name="Soler")
        bruno = make_sales("bruno", first_name="Bruno", last_name="Vega")
        today = timezone.localdate()
        elena = make_client(ana, "Elena", "Ruiz", estimated_value=Decimal("12500.50"))
        make_client(ana, "Pablo", "Gómez", status="won", estimated_value=Decimal("3000"))
        make_client(ana, "Marta", "Vidal", status="lost")
        make_client(bruno, "Ajeno", "Cliente", estimated_value=Decimal("999"))
        make_interaction(elena, ana, type="call", description="Llamada", occurred_at=timezone.now())
        make_followup(elena, due_date=today)
        make_followup(make_client(ana, "Luis", "Mora"), due_date=today - timedelta(days=1))

        def scenario(page):
            login(page, self.live_server_url, "ana")
            expect(page.get_by_role("heading", name="Dashboard", exact=True)).to_be_visible()
            expect(page.locator(".grid-kpi5")).to_contain_text("12.500,50 €")
            expect(page.locator(".grid-kpi5")).to_contain_text("50 %")
            expect(page.locator(".chart.chart--ready canvas")).to_be_visible()
            expect(page.get_by_text("Ajeno")).to_have_count(0)
            expect(page.locator(".followup-card--today")).to_contain_text("Elena Ruiz")
            expect(page.locator(".followup-card--overdue")).to_contain_text("Luis Mora")
            expect(page.get_by_text("Ana Soler registró llamada telefónica con")).to_be_visible()
            save_screenshot("dashboard-1440.png", page.screenshot(full_page=True))
            page.locator(".followup-card--overdue .followup-card__head").click()
            expect(page.locator(".segmented__item[aria-current=page]")).to_contain_text("Vencidos")
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(self.url("/"))
            save_screenshot("dashboard-390.png", page.screenshot(full_page=True))
            assert page.evaluate("document.documentElement.scrollWidth") <= 390

        self.browse(scenario)
