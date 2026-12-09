from decimal import Decimal
from pathlib import Path
import unittest

import medusa_client
from oa_client import OAClient
import tax_provider


class LosAngelesRateTests(unittest.TestCase):
    def test_city_rate_and_sample_order(self):
        path = Path(__file__).resolve().parents[1] / "samples/carts.json"
        carts = map(medusa_client.normalize, medusa_client.extract(str(path)))
        cart = next(c for c in carts if c["city"] == "Los Angeles")
        self.assertEqual(cart["subtotal"], Decimal("500"))
        skill = OAClient(token=None).get_skill("us-sales-tax-rates")
        for subtotal, city_tax, region_tax in (("500", "51.25", "36.25"), ("1000", "102.50", "72.50")):
            with self.subTest(subtotal=subtotal):
                result = tax_provider.check({**cart, "subtotal": Decimal(subtotal)}, skill)
                self.assertEqual(result["oa_rate"], Decimal("0.1025"))
                self.assertEqual(result["oa_tax"], Decimal(city_tax))
                self.assertEqual(result["medusa_tax"], Decimal(region_tax))
