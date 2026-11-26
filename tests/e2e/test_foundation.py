import os

from django.test import override_settings
from playwright.sync_api import expect

from .base import E2ETestCase


class FoundationSmokeTests(E2ETestCase):
    def test_fnd_04_styles_and_local_assets_load_without_errors(self):
        def scenario(page):
            failed = []
            page.on(
                "response",
                lambda response: (
                    failed.append(response.url)
                    if "/static/" in response.url and response.status >= 400
                    else None
                ),
            )
            external = []
            page.on(
                "request",
                lambda request: (
                    external.append(request.url)
                    if not request.url.startswith(self.live_server_url)
                    else None
                ),
            )
            page.goto(self.url("/no-existe/"))
            expect(page.get_by_role("heading", name="Página no encontrada")).to_be_visible()
            page.wait_for_load_state("networkidle")
            body_bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
            font = page.evaluate("getComputedStyle(document.body).fontFamily")
            fonts_ready = page.evaluate(
                "document.fonts.ready.then(() => document.fonts.check('16px Inter'))"
            )
            return failed, external, body_bg, font, fonts_ready

        failed, external, body_bg, font, fonts_ready = self.browse(scenario)
        self.assertEqual(failed, [])
        self.assertEqual(external, [])
        self.assertEqual(body_bg, "rgb(247, 247, 249)")
        self.assertIn("Inter", font)
        self.assertTrue(fonts_ready)

    def test_fnd_03_error_page_has_no_horizontal_overflow_on_mobile(self):
        def scenario(page):
            page.goto(self.url("/no-existe/"))
            return page.evaluate(
                "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
            )

        self.assertTrue(self.browse(scenario, viewport={"width": 390, "height": 844}))


@override_settings(ROOT_URLCONF="tests.e2e.layout_urls")
class ShellLayoutTests(E2ETestCase):
    def test_fnd_03_shell_renders_header_blocks_and_icons(self):
        def scenario(page):
            page.goto(self.url("/sample/"))
            expect(page.get_by_role("heading", name="Página de muestra")).to_be_visible()
            expect(page.get_by_role("link", name="Nueva acción")).to_be_visible()
            icon_width = page.locator(".btn--primary svg.icon").evaluate(
                "el => el.getBoundingClientRect().width"
            )
            sprite_ok = page.evaluate(
                "fetch(document.querySelector('svg.icon use').getAttribute('href')"
                ".split('#')[0]).then(r => r.ok)"
            )
            return icon_width, sprite_ok, page.screenshot()

        icon_width, sprite_ok, shot = self.browse(scenario)
        self.assertGreater(icon_width, 0)
        self.assertTrue(sprite_ok)
        self._save("shell-1440.png", shot)

    def test_fnd_03_mobile_menu_opens_and_closes_with_escape(self):
        def scenario(page):
            page.goto(self.url("/sample/"))
            sidebar = page.locator("#sidebar")
            expect(sidebar).not_to_be_in_viewport()
            expect(page.get_by_role("link", name="Nueva acción")).to_be_visible()
            menu = page.get_by_role("button", name="Abrir menú")
            menu.click()
            expect(sidebar).to_be_in_viewport()
            expect(menu).to_have_attribute("aria-expanded", "true")
            page.keyboard.press("Escape")
            expect(sidebar).not_to_be_in_viewport()
            focused_is_menu = page.evaluate(
                "document.activeElement.getAttribute('aria-label') === 'Abrir menú'"
            )
            no_overflow = page.evaluate(
                "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
            )
            return focused_is_menu, no_overflow, page.screenshot()

        focused_is_menu, no_overflow, shot = self.browse(
            scenario, viewport={"width": 390, "height": 844}
        )
        self.assertTrue(focused_is_menu)
        self.assertTrue(no_overflow)
        self._save("shell-390.png", shot)

    def _save(self, name, data):
        directory = os.environ.get("E2E_SCREENSHOTS")
        if directory:
            with open(os.path.join(directory, name), "wb") as handle:
                handle.write(data)
