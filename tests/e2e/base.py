"""Playwright end-to-end test base.

The Playwright sync API runs an asyncio event loop in the thread that owns it.
Django refuses ORM access from a thread with a running event loop, so the
browser lives in a dedicated worker thread. Tests keep using the ORM in their
own thread and send browser steps to the worker with ``self.browse(fn)``,
where ``fn`` receives a fresh ``Page``. Django's async-safety checks stay on.
"""

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import tag

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
STEP_TIMEOUT_SECONDS = 120


class BrowserWorker:
    def __init__(self):
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="playwright")
        self._playwright = None
        self._browser = None

    def submit(self, fn, *args, **kwargs):
        return self._executor.submit(fn, *args, **kwargs).result(timeout=STEP_TIMEOUT_SECONDS)

    def start(self):
        def _start():
            from playwright.sync_api import sync_playwright

            self._playwright = sync_playwright().start()
            headless = os.environ.get("E2E_HEADED", "") != "1"
            self._browser = self._playwright.chromium.launch(headless=headless)

        self.submit(_start)

    def stop(self):
        def _stop():
            if self._browser:
                self._browser.close()
            if self._playwright:
                self._playwright.stop()

        try:
            self.submit(_stop)
        finally:
            self._executor.shutdown(wait=True)

    def new_context(self, **options):
        return self._browser.new_context(locale="es-ES", timezone_id="Europe/Madrid", **options)


@tag("e2e")
class E2ETestCase(StaticLiveServerTestCase):
    viewport = {"width": 1440, "height": 900}

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.worker = BrowserWorker()
        try:
            cls.worker.start()
        except Exception:
            cls.worker.stop()
            super().tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.worker.stop()
        super().tearDownClass()

    def url(self, path):
        return f"{self.live_server_url}{path}"

    def browse(self, fn, viewport=None, **context_options):
        """Run ``fn(page)`` in the browser thread with an isolated context.

        Returns whatever ``fn`` returns. On failure a screenshot is stored in
        ``tests/e2e/artifacts/`` (git-ignored) and the exception is re-raised.
        """
        test_id = self.id()

        def _run():
            context = self.worker.new_context(viewport=viewport or self.viewport, **context_options)
            page = context.new_page()
            page.set_default_timeout(10_000)
            try:
                return fn(page)
            except Exception:
                ARTIFACTS_DIR.mkdir(exist_ok=True)
                page.screenshot(path=str(ARTIFACTS_DIR / f"{test_id}.png"), full_page=True)
                raise
            finally:
                context.close()

        return self.worker.submit(_run)
