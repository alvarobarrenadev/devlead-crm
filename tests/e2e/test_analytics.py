import csv
import io
from datetime import datetime
from decimal import Decimal

from django.utils import timezone
from playwright.sync_api import expect

from apps.clients.models import Client
from apps.core.tests.factories import make_admin, make_client, make_sales

from .base import E2ETestCase
from .helpers import login, logout, save_screenshot


class AnalyticsExportTests(E2ETestCase):
    def test_e2e_09_period_changes_metrics_and_csv_is_scoped(self):
        make_admin("laura", first_name="Laura", last_name="Méndez")
        ana = make_sales("ana", first_name="Ana", last_name="Soler")
        bruno = make_sales("bruno", first_name="Bruno", last_name="Vega")
        today = timezone.localdate()
        make_client(ana, "Elena", "Ruiz", estimated_value=Decimal("12500.50"))
        older = make_client(ana, "=Pablo", "Gómez", status="won")
        # Created at the start of the year (outside the current month unless it is January).
        Client.objects.filter(pk=older.pk).update(
            created_at=timezone.make_aware(datetime(today.year, 1, 1, 9, 0))
        )
        make_client(bruno, "Ajeno", "Cliente")

        def scenario(page):
            login(page, self.live_server_url, "ana")
            page.get_by_role("link", name="Estadísticas").click()
            kpis = page.locator(".grid-kpi5")
            expected_month = 2 if today.month == 1 else 1
            expect(kpis.locator(".kpi").first).to_contain_text(str(expected_month))
            expect(page.get_by_text("Rendimiento por comercial")).to_have_count(0)
            page.get_by_role("link", name="Año").click()
            expect(page.locator(".segmented__item[aria-current=page]")).to_have_text("Año")
            expect(kpis.locator(".kpi").first).to_contain_text("2")
            expect(page.locator(".chart.chart--ready canvas")).to_be_visible()
            save_screenshot("analytics-1440.png", page.screenshot(full_page=True))

            page.get_by_role("link", name="Clientes", exact=True).click()
            page.get_by_label("Buscar clientes").fill("Elena")
            page.get_by_role("button", name="Filtrar").click()
            with page.expect_download() as info:
                page.get_by_role("link", name="Exportar CSV").click()
            download = info.value
            assert download.suggested_filename == f"devlead-clientes-{today:%Y-%m-%d}.csv"
            with open(download.path(), encoding="utf-8-sig") as handle:
                rows = list(csv.reader(io.StringIO(handle.read()), delimiter=";"))
            assert [row[0] for row in rows[1:]] == ["Elena"], rows
            with page.expect_download() as info:
                page.goto(self.url("/clients/"))
                page.get_by_role("link", name="Exportar CSV").click()
            with open(info.value.path(), encoding="utf-8-sig") as handle:
                names = sorted(row[0] for row in list(csv.reader(handle, delimiter=";"))[1:])
            assert names == ["'=Pablo", "Elena"], names
            logout(page)

            login(page, self.live_server_url, "laura")
            page.goto(self.url("/analytics/?period=year"))
            expect(page.get_by_role("heading", name="Rendimiento por comercial")).to_be_visible()
            expect(page.locator(".performance-table")).to_contain_text("Bruno Vega")
            save_screenshot("analytics-admin-1440.png", page.screenshot(full_page=True))
            page.set_viewport_size({"width": 390, "height": 844})
            page.reload()
            save_screenshot("analytics-390.png", page.screenshot(full_page=True))
            assert page.evaluate("document.documentElement.scrollWidth") <= 390

        self.browse(scenario)
