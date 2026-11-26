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
