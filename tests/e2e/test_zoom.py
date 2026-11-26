"""VAL-03 / design-system.md: the interface must stay usable at 200 % browser zoom.

A 1440x900 window at 200 % zoom lays out like a 720x450 CSS viewport with a
device pixel ratio of 2; that is what these tests reproduce.
"""

from io import StringIO

from django.core.management import call_command
from playwright.sync_api import expect

from apps.clients.models import Client
from apps.companies.models import Company

from .base import E2ETestCase
from .helpers import login, save_screenshot

ZOOM_200 = {"width": 720, "height": 450}
DEMO_PASSWORD = "Demo-Local-2026!"

# Elements that report hidden overflow on purpose (scrollers or ellipsis).
INTENTIONAL = ".table-wrap, .kanban, .kanban__cards, .followup-card__client, .kanban__label, .chart"

OVERFLOW_PROBE = """(intentional) => {
  const root = document.documentElement;
  const clipped = [];
  for (const el of document.querySelectorAll('.app__content *')) {
    if (el.closest(intentional)) continue;
    const style = getComputedStyle(el);
    if (style.position === 'absolute' && style.clip !== 'auto') continue;
    const hidesOverflow = style.overflowX !== 'visible' && el.clientWidth > 0;
    if (hidesOverflow && el.scrollWidth > el.clientWidth + 1) {
      clipped.push(el.tagName.toLowerCase() + '.' + el.className);
    }
  }
  return {scroll: root.scrollWidth, width: root.clientWidth, clipped};
}"""


class Zoom200Tests(E2ETestCase):
    def setUp(self):
        call_command("seed_demo", password=DEMO_PASSWORD, allow_non_debug=True, stdout=StringIO())

    def check(self, page, path, name):
        response = page.goto(self.url(path))
        assert response.status == 200, (path, response.status)
        expect(page.locator(".header h1, .header .page-title").first).to_be_visible()
        result = page.evaluate(OVERFLOW_PROBE, INTENTIONAL)
        assert result["scroll"] <= result["width"], f"Scroll horizontal en {path}: {result}"
        assert not result["clipped"], f"Contenido recortado en {path}: {result['clipped']}"
        save_screenshot(f"zoom200-{name}.png", page.screenshot(full_page=True))

    def test_val_03_sales_pages_at_200_percent(self):
        client = Client.objects.get(first_name="Jordi")

        def scenario(page):
            login(page, self.live_server_url, "carlos", DEMO_PASSWORD)
            for path, name in [
                ("/", "dashboard"),
                ("/clients/", "clients"),
                (f"/clients/{client.pk}/", "client-detail"),
                ("/clients/new/", "client-form"),
                ("/clients/pipeline/", "pipeline"),
                ("/followups/", "followups"),
                ("/interactions/new/", "interaction-form"),
                ("/analytics/", "analytics"),
                ("/companies/", "companies"),
                ("/profile/", "profile"),
            ]:
                self.check(page, path, name)

            # The menu must still open and be operable at this zoom level.
            page.goto(self.url("/"))
            page.get_by_role("button", name="Abrir menú").click()
            expect(page.get_by_role("link", name="Seguimientos")).to_be_visible()
            page.keyboard.press("Escape")
            expect(page.get_by_role("button", name="Abrir menú")).to_be_focused()

        self.browse(scenario, viewport=ZOOM_200, device_scale_factor=2)

    def test_val_03_admin_pages_and_login_at_200_percent(self):
        company = Company.objects.get(name="Nórdica Muebles")

        def scenario(page):
            page.goto(self.url("/login/"))
            result = page.evaluate(OVERFLOW_PROBE, INTENTIONAL)
            assert result["scroll"] <= result["width"], result
            save_screenshot("zoom200-login.png", page.screenshot(full_page=True))
            login(page, self.live_server_url, "laura", DEMO_PASSWORD)
            for path, name in [
                ("/team/", "team"),
                ("/team/new/", "team-form"),
                ("/analytics/?period=year", "analytics-admin"),
                (f"/companies/{company.pk}/", "company-detail"),
                ("/companies/new/", "company-form"),
            ]:
                self.check(page, path, name)

        self.browse(scenario, viewport=ZOOM_200, device_scale_factor=2)
