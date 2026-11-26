from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from playwright.sync_api import expect

from apps.clients.models import Client
from apps.core.tests.factories import (
    make_admin,
    make_client,
    make_company,
    make_followup,
    make_interaction,
    make_sales,
)

from .base import E2ETestCase
from .helpers import login, logout, save_screenshot


class ClientFlowsTests(E2ETestCase):
    def setUp(self):
        self.admin = make_admin("laura", first_name="Laura", last_name="Méndez")
        self.ana = make_sales("ana", first_name="Ana", last_name="Soler")
        self.bruno = make_sales("bruno", first_name="Bruno", last_name="Vega")

    def test_e2e_02_admin_creates_company_and_client(self):
        def scenario(page):
            login(page, self.live_server_url, "laura")
            page.goto(self.url("/companies/new/"))
            page.get_by_label("Nombre").fill("Estudio Norte")
            page.get_by_role("button", name="Crear empresa").click()
            expect(page.get_by_role("heading", name="Estudio Norte").first).to_be_visible()

            page.get_by_role("link", name="Clientes", exact=True).click()
            page.get_by_role("link", name="Nuevo cliente").first.click()
            page.get_by_label("Nombre", exact=True).fill("Elena")
            page.get_by_label("Apellidos").fill("Ruiz")
            page.get_by_label("Email").fill("elena@example.com")
            page.get_by_label("Empresa").select_option(label="Estudio Norte")
            page.get_by_label("Comercial responsable").select_option(label="Ana Soler")
            page.get_by_label("Servicio").select_option("web_app")
            page.get_by_label("Valor estimado (€)").fill("12500,50")
            save_screenshot("client-form-1440.png", page.screenshot(full_page=True))
            page.get_by_role("button", name="Crear cliente").click()
            expect(page.get_by_role("status")).to_contain_text("Cliente Elena Ruiz creado.")
            expect(page.get_by_text("12.500,50 €")).to_be_visible()
            save_screenshot("client-detail-1440.png", page.screenshot(full_page=True))

            page.get_by_role("link", name="Estudio Norte").first.click()
            expect(page.get_by_role("link", name="Elena Ruiz", exact=True)).to_be_visible()
            save_screenshot("company-detail-clients-1440.png", page.screenshot(full_page=True))

        self.browse(scenario)
        client = Client.objects.get()
        self.assertEqual(client.assigned_to, self.ana)
        self.assertEqual(client.estimated_value, Decimal("12500.50"))

    def test_e2e_03_sales_edits_and_searches_own_clients(self):
        make_client(self.ana, "Lucía", "Martín", email="lucia@correo.es")
        make_client(self.ana, "Pablo", "Gómez")
        make_client(self.bruno, "Secreto", "Ajeno")

        def scenario(page):
            login(page, self.live_server_url, "ana")
            page.get_by_role("link", name="Clientes", exact=True).click()
            expect(page.get_by_role("heading", name="Clientes", exact=True)).to_be_visible()
            expect(page.get_by_text("Secreto")).to_have_count(0)
            save_screenshot("client-list-1440.png", page.screenshot(full_page=True))
            page.get_by_label("Buscar clientes").fill("MARTÍN")
            page.get_by_role("button", name="Filtrar").click()
            expect(page.get_by_role("link", name="Lucía Martín", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="Pablo Gómez", exact=True)).to_have_count(0)
            page.get_by_role("link", name="Editar Lucía Martín").click()
            expect(page.get_by_label("Comercial responsable")).to_have_count(0)
            page.get_by_label("Cargo").fill("Directora de marketing")
            page.get_by_label("Estado comercial").select_option("won")
            page.get_by_role("button", name="Guardar cambios").click()
            expect(page.get_by_text("Directora de marketing").first).to_be_visible()
            expect(page.get_by_text("cerrado el")).to_be_visible()

        self.browse(scenario)
        lucia = Client.objects.get(first_name="Lucía")
        self.assertEqual(lucia.status, "won")
        self.assertIsNotNone(lucia.closed_at)

    def test_e2e_07_reassignment_moves_access(self):
        target = make_client(self.ana, "Elena", "Ruiz")
        source = make_interaction(
            target,
            self.ana,
            type="call",
            description="Llamada inicial de Ana.",
            occurred_at=timezone.now() - timedelta(days=1),
        )
        make_followup(
            target,
            due_date=timezone.localdate() + timedelta(days=3),
            source_interaction=source,
        )

        def scenario(page):
            login(page, self.live_server_url, "laura")
            page.goto(self.url(f"/clients/{target.pk}/"))
            page.get_by_role("link", name="Reasignar").click()
            page.get_by_label("Nuevo comercial responsable").select_option(label="Bruno Vega")
            page.get_by_role("button", name="Reasignar").click()
            expect(page.get_by_role("status")).to_contain_text("reasignado a Bruno Vega")
            logout(page)

            login(page, self.live_server_url, "ana")
            response = page.goto(self.url(f"/clients/{target.pk}/"))
            assert response.status == 404
            logout_page = page.goto(self.url("/clients/"))
            assert logout_page.status == 200
            expect(page.get_by_text("Elena Ruiz")).to_have_count(0)
            page.goto(self.url("/followups/"))
            expect(page.get_by_text("Elena Ruiz")).to_have_count(0)
            logout(page)

            # The new owner inherits the full history and the pending follow-up.
            login(page, self.live_server_url, "bruno")
            page.goto(self.url(f"/clients/{target.pk}/"))
            expect(page.get_by_text("Llamada inicial de Ana.")).to_be_visible()
            expect(page.get_by_text("Próximo seguimiento:")).to_be_visible()
            page.goto(self.url("/followups/"))
            expect(page.get_by_role("link", name="Elena Ruiz", exact=True)).to_be_visible()

        self.browse(scenario)

    def test_e2e_08_role_differences(self):
        foreign = make_client(self.bruno, "Ajeno", "Cliente")
        company = make_company("Solo Bruno")
        Client.objects.filter(pk=foreign.pk).update(company=company)

        def scenario(page):
            login(page, self.live_server_url, "ana")
            expect(page.get_by_role("link", name="Equipo comercial")).to_have_count(0)
            assert page.goto(self.url("/team/")).status == 403
            assert page.goto(self.url(f"/clients/{foreign.pk}/")).status == 404
            assert page.goto(self.url(f"/companies/{company.pk}/")).status == 404
            assert page.goto(self.url("/companies/new/")).status == 403
            logout_target = page.goto(self.url("/profile/"))
            assert logout_target.status == 200
            logout(page)
            login(page, self.live_server_url, "laura")
            page.get_by_role("link", name="Equipo comercial").click()
            expect(page.get_by_role("cell", name="ana", exact=True)).to_be_visible()
            save_screenshot("team-list-1440.png", page.screenshot(full_page=True))

        self.browse(scenario)
