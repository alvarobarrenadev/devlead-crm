from django.test import Client, TestCase
from django.urls import reverse

from apps.companies.forms import CompanyForm
from apps.companies.models import Company
from apps.core.tests.factories import make_admin, make_company, make_sales


class CompanyModelAndFormTests(TestCase):
    def test_com_04_company_has_no_owner_field(self):
        names = {field.name for field in Company._meta.get_fields()}
        self.assertFalse({"owner", "assigned_to", "responsible"} & names)
        self.assertNotIn("owner", CompanyForm().fields)

    def test_com_02_company_without_clients_is_valid(self):
        form = CompanyForm(data={"name": "Estudio Norte"})
        self.assertTrue(form.is_valid(), form.errors)

    def test_name_is_required_and_trimmed(self):
        self.assertFalse(CompanyForm(data={"name": "   "}).is_valid())
        form = CompanyForm(data={"name": "  Estudio Norte  "})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["name"], "Estudio Norte")

    def test_website_only_http_or_https(self):
        for url in ("javascript:alert(1)", "ftp://example.com", "notaurl"):
            with self.subTest(url=url):
                form = CompanyForm(data={"name": "X", "website": url})
                self.assertFalse(form.is_valid())
                self.assertIn("website", form.errors)
        for url in ("https://example.com", "http://example.com/path"):
            with self.subTest(url=url):
                self.assertTrue(CompanyForm(data={"name": "X", "website": url}).is_valid())

    def test_name_is_not_unique(self):
        make_company("Repetida")
        self.assertTrue(CompanyForm(data={"name": "Repetida"}).is_valid())


class CompanyPermissionTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.sales = make_sales()
        self.company = make_company()

    def test_com_01_sales_gets_403_on_management_get_and_post(self):
        self.client.force_login(self.sales)
        urls = [
            reverse("companies:create"),
            reverse("companies:edit", args=[self.company.pk]),
            reverse("companies:delete", args=[self.company.pk]),
        ]
        for url in urls:
            for method in ("get", "post"):
                with self.subTest(url=url, method=method):
                    response = getattr(self.client, method)(url, {"name": "Hack"})
                    self.assertEqual(response.status_code, 403)
        self.company.refresh_from_db()
        self.assertEqual(self.company.name, "Vortex Labs")
        self.assertEqual(Company.objects.count(), 1)

    def test_com_05_sales_without_linked_clients_sees_no_company(self):
        self.client.force_login(self.sales)
        response = self.client.get(reverse("companies:list"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Vortex Labs")
        detail = self.client.get(reverse("companies:detail", args=[self.company.pk]))
        self.assertEqual(detail.status_code, 404)

    def test_anonymous_redirected(self):
        response = self.client.get(reverse("companies:list"))
        self.assertEqual(response.status_code, 302)


class CompanyCrudTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.client.force_login(self.admin)

    def test_admin_creates_company(self):
        response = self.client.post(
            reverse("companies:create"),
            {
                "name": "Estudio Norte",
                "sector": "Arquitectura",
                "website": "https://norte.example.com",
                "email": "hola@norte.example.com",
                "phone": "+34 600 000 000",
                "address": "Calle Mayor 1",
                "description": "Estudio de arquitectura.",
            },
        )
        company = Company.objects.get(name="Estudio Norte")
        self.assertRedirects(
            response, reverse("companies:detail", args=[company.pk]), fetch_redirect_response=False
        )

    def test_com_02_empty_company_visible_to_admin(self):
        company = make_company("Vacía SL")
        self.assertContains(self.client.get(reverse("companies:list")), "Vacía SL")
        detail = self.client.get(reverse("companies:detail", args=[company.pk]))
        self.assertEqual(detail.status_code, 200)

    def test_admin_edits_company(self):
        company = make_company()
        self.client.post(
            reverse("companies:edit", args=[company.pk]),
            {"name": "Vortex Studio", "sector": "SaaS"},
        )
        company.refresh_from_db()
        self.assertEqual(company.name, "Vortex Studio")

    def test_com_07_get_delete_does_not_delete_and_post_deletes(self):
        company = make_company()
        url = reverse("companies:delete", args=[company.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Company.objects.filter(pk=company.pk).exists())
        response = self.client.post(url)
        self.assertRedirects(response, reverse("companies:list"), fetch_redirect_response=False)
        self.assertFalse(Company.objects.filter(pk=company.pk).exists())

    def test_delete_requires_csrf(self):
        company = make_company()
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        response = client.post(reverse("companies:delete", args=[company.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Company.objects.filter(pk=company.pk).exists())

    def test_unknown_company_404(self):
        self.assertEqual(
            self.client.get(reverse("companies:detail", args=[999999])).status_code, 404
        )

    def test_sec_03_company_data_is_escaped(self):
        company = make_company("<script>alert(1)</script>", description="<b>x</b>")
        response = self.client.get(reverse("companies:detail", args=[company.pk]))
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertNotContains(response, "<b>x</b>")


class CompanyListingTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.client.force_login(self.admin)
        self.url = reverse("companies:list")

    def names(self, response):
        return [company.name for company in response.context["page_obj"].object_list]

    def test_com_09_paginates_eight_per_page(self):
        for index in range(9):
            make_company(f"Empresa {index:02d}")
        first = self.client.get(self.url)
        self.assertEqual(len(self.names(first)), 8)
        second = self.client.get(self.url, {"page": 2})
        self.assertEqual(self.names(second), ["Empresa 08"])

    def test_com_09_default_order_name_asc_with_pk_tiebreak(self):
        first = make_company("Beta")
        second = make_company("Beta")
        make_company("Alfa")
        response = self.client.get(self.url)
        self.assertEqual(self.names(response), ["Alfa", "Beta", "Beta"])
        ids = [company.pk for company in response.context["page_obj"].object_list]
        self.assertLess(ids.index(first.pk), ids.index(second.pk))

    def test_com_09_sort_desc_and_invalid_sort_falls_back(self):
        make_company("Alfa")
        make_company("Zeta")
        self.assertEqual(self.names(self.client.get(self.url, {"sort": "-name"})), ["Zeta", "Alfa"])
        for value in ("__evil", "password", "-id;drop", "sector"):
            with self.subTest(value=value):
                response = self.client.get(self.url, {"sort": value})
                self.assertEqual(self.names(response), ["Alfa", "Zeta"])

    def test_com_09_search_by_name_or_sector_case_insensitive(self):
        make_company("Panadería Sol", sector="Alimentación")
        make_company("Clínica Mar", sector="Salud")
        self.assertEqual(self.names(self.client.get(self.url, {"q": "SOL"})), ["Panadería Sol"])
        self.assertEqual(self.names(self.client.get(self.url, {"q": "salud"})), ["Clínica Mar"])

    def test_com_09_sector_filter_and_combination(self):
        make_company("Panadería Sol", sector="Alimentación")
        make_company("Clínica Mar", sector="Salud")
        make_company("Clínica Sol", sector="Salud")
        response = self.client.get(self.url, {"sector": "Salud", "q": "sol"})
        self.assertEqual(self.names(response), ["Clínica Sol"])

    def test_filters_are_preserved_in_pagination_links(self):
        for index in range(9):
            make_company(f"Salud {index}", sector="Salud")
        response = self.client.get(self.url, {"sector": "Salud", "q": "salud"})
        self.assertContains(response, "page=2")
        self.assertContains(response, "sector=Salud")

    def test_empty_states_are_distinguished(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Todavía no hay empresas")
        make_company("Alfa")
        response = self.client.get(self.url, {"q": "zzz"})
        self.assertContains(response, "No hay resultados")
