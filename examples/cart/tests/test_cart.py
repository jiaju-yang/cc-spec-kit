import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cart import total


class CartTests(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([]), 0)
        self.assertEqual(total([(125, 2), (50, 1)]), 300)

    def test_invalid_lines(self):
        for line in [(-1, 1), (10, 0), (True, 1), (1, 1.5)]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                total([line])
