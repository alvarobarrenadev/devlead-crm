from datetime import timedelta

from django.utils import timezone
from playwright.sync_api import expect

from apps.core.tests.factories import make_client, make_sales
from apps.followups.models import FollowUp
from apps.interactions.models import Interaction

from .base import E2ETestCase
from .helpers import login, save_screenshot


class FollowUpFlowTests(E2ETestCase):
    def setUp(self):
        self.ana = make_sales("ana", first_name="Ana", last_name="Soler")
        self.target = make_client(self.ana, "Elena", "Ruiz")

    def test_e2e_04_interaction_with_followup(self):
        due = timezone.localdate() + timedelta(days=5)

        def scenario(page):
            login(page, self.live_server_url, "ana")
            page.goto(self.url(f"/clients/{self.target.pk}/"))
            expect(page.get_by_text("Sin seguimiento pendiente.")).to_be_visible()
            page.get_by_role("link", name="Registrar interacción").first.click()
            page.get_by_label("Tipo").select_option("call")
            page.get_by_label("Descripción").fill("Llamada para revisar la propuesta.")
            page.get_by_label("Próximo seguimiento").fill(due.isoformat())
            save_screenshot("interaction-followup-form-1440.png", page.screenshot(full_page=True))
            page.get_by_role("button", name="Registrar interacción").click()
            expect(page.get_by_role("status")).to_contain_text("seguimiento programado")
            expect(page.get_by_text(f"Próximo seguimiento: {due:%d/%m/%Y}")).to_be_visible()
            expect(page.locator(".followup-summary__date")).to_contain_text(f"{due:%d/%m/%Y}")
            save_screenshot("client-detail-followup-1440.png", page.screenshot(full_page=True))

            # A second interaction with a date asks for confirmation before moving it.
            page.goto(self.url(f"/interactions/new/?client={self.target.pk}"))
            page.get_by_label("Tipo").select_option("email")
            page.get_by_label("Descripción").fill("Envío de presupuesto revisado.")
            later = due + timedelta(days=7)
            page.get_by_label("Próximo seguimiento").fill(later.isoformat())
            page.get_by_role("button", name="Registrar interacción").click()
            expect(
                page.get_by_role("heading", name="Ya existe un seguimiento pendiente")
            ).to_be_visible()
            save_screenshot("followup-conflict-1440.png", page.screenshot(full_page=True))
            page.get_by_role("button", name=f"Reprogramar al {later:%d/%m/%Y}").click()
            expect(page.get_by_text(f"Próximo seguimiento: {later:%d/%m/%Y}")).to_be_visible()

        self.browse(scenario)
        followup = FollowUp.objects.get()
        self.assertEqual(followup.due_date, due + timedelta(days=7))
        self.assertEqual(followup.source_interaction, Interaction.objects.get(type="email"))
        self.assertEqual(Interaction.objects.count(), 2)

    def test_e2e_05_reschedule_then_complete(self):
        today = timezone.localdate()

        def scenario(page):
            login(page, self.live_server_url, "ana")
            page.goto(self.url(f"/followups/new/?client={self.target.pk}"))
            page.get_by_label("Fecha prevista").fill(today.isoformat())
            page.get_by_role("button", name="Programar seguimiento").click()
            expect(page.get_by_role("status")).to_contain_text("Seguimiento programado.")

            page.goto(self.url("/followups/?category=today"))
            expect(page.get_by_role("link", name="Elena Ruiz", exact=True)).to_be_visible()
            save_screenshot("followup-list-1440.png", page.screenshot(full_page=True))
            page.get_by_role("link", name="Reprogramar seguimiento de Elena Ruiz").click()
            page.get_by_label("Nueva fecha").fill((today + timedelta(days=2)).isoformat())
            page.get_by_role("button", name="Reprogramar").click()
            expect(page.get_by_role("status")).to_contain_text("Seguimiento reprogramado.")
            expect(page.get_by_text("No hay seguimientos en esta categoría")).to_be_visible()

            page.goto(self.url("/followups/?category=upcoming"))
            page.get_by_role("button", name="Completar seguimiento de Elena Ruiz").click()
            expect(page.get_by_role("status")).to_contain_text("Seguimiento completado.")
            page.goto(self.url("/followups/?category=completed"))
            expect(page.get_by_role("link", name="Elena Ruiz", exact=True)).to_be_visible()
            expect(
                page.get_by_role("button", name="Completar seguimiento de Elena Ruiz")
            ).to_have_count(0)
            page.set_viewport_size({"width": 390, "height": 844})
            save_screenshot("followup-list-390.png", page.screenshot(full_page=True))

        self.browse(scenario)
        followup = FollowUp.objects.get()
        self.assertEqual(followup.status, "completed")
        self.assertEqual(followup.due_date, today + timedelta(days=2))
