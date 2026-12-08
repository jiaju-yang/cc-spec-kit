import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cart


class CartDiscountTests(unittest.TestCase):
    """Cart component and contract tests; pricing is replaced by a test double."""

    def test_discount_is_subtracted_from_the_total(self):
        with mock.patch.object(cart.pricing, "discount", return_value=100) as discount:
            self.assertEqual(cart.total_with_discount([(500, 2)], "ANY"), 900)
        discount.assert_called_once_with(1000, "ANY")

    def test_empty_cart_with_a_valid_code_totals_zero(self):
        with mock.patch.object(cart.pricing, "discount", return_value=0):
            self.assertEqual(cart.total_with_discount([], "ANY"), 0)

    def test_rejected_code_is_an_error_not_an_undiscounted_total(self):
        with mock.patch.object(cart.pricing, "discount", side_effect=ValueError("unknown")):
            with self.assertRaises(ValueError):
                cart.total_with_discount([(500, 2)], "BAD")

    def test_invalid_lines_are_rejected_before_pricing_is_consulted(self):
        with mock.patch.object(cart.pricing, "discount") as discount:
            with self.assertRaises(ValueError):
                cart.total_with_discount([(-1, 1)], "ANY")
        discount.assert_not_called()
