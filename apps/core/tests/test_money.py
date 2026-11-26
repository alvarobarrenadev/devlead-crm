from decimal import Decimal

from django.test import SimpleTestCase

from apps.core.templatetags.ui import money


class MoneyFilterTests(SimpleTestCase):
    def test_met_08_spanish_format_keeps_cents(self):
        self.assertEqual(money(Decimal("12500.5")), "12.500,50 €")
        self.assertEqual(money(Decimal("0")), "0,00 €")
        self.assertEqual(money(Decimal("12.34")), "12,34 €")
        self.assertEqual(money(Decimal("1234567.89")), "1.234.567,89 €")
        self.assertEqual(money(None), "0,00 €")
