import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pricing import discount


class PricingTests(unittest.TestCase):
    """Pricing component and contract tests; the component needs no other component."""

    def test_each_code_grants_its_percentage_rounded_down(self):
        self.assertEqual(discount(1000, "SAVE10"), 100)
        self.assertEqual(discount(1005, "SAVE10"), 100)
        self.assertEqual(discount(1001, "HALF"), 500)

    def test_zero_subtotal_has_no_discount(self):
        self.assertEqual(discount(0, "SAVE10"), 0)

    def test_discount_never_exceeds_the_subtotal(self):
        for subtotal in (0, 1, 99, 1000):
            for code in ("SAVE10", "HALF"):
                self.assertLessEqual(discount(subtotal, code), subtotal)

    def test_unknown_and_malformed_codes_are_rejected(self):
        for code in ("save10", "NOPE", "", None, 10):
            with self.subTest(code=code), self.assertRaises(ValueError):
                discount(1000, code)

    def test_invalid_subtotals_are_rejected(self):
        for subtotal in (-1, 1.5, True, "10"):
            with self.subTest(subtotal=subtotal), self.assertRaises(ValueError):
                discount(subtotal, "SAVE10")
