import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cart import total_with_discount


class CartPricingIntegrationTests(unittest.TestCase):
    """Integration across the cart -> pricing boundary with the real pricing component."""

    def test_known_code_discounts_the_cart_total(self):
        self.assertEqual(total_with_discount([(500, 2)], "SAVE10"), 900)

    def test_empty_cart_with_a_valid_code_totals_zero(self):
        self.assertEqual(total_with_discount([], "SAVE10"), 0)

    def test_unknown_code_is_rejected(self):
        with self.assertRaises(ValueError):
            total_with_discount([(500, 2)], "NOPE")

    def test_discounted_total_stays_within_bounds(self):
        for code in ("SAVE10", "HALF"):
            result = total_with_discount([(333, 3)], code)
            self.assertTrue(0 <= result <= 999)
