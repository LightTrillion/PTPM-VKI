"""
DDT: данные вынесены в tests/cases.txt, тестовый код остаётся стабильным.
Каждый набор показывается в отчёте отдельно благодаря subTest().
"""

import unittest
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from triangle_calculator import TriangleCalculator

CASES_FILE = Path(__file__).resolve().parent / "cases.txt"


def triangle_cases(path=CASES_FILE):
    """Генератор: отделяет подготовку данных от проверки."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            a, b, c, expected = line.split(";")
            yield a, b, c, expected


class TestCalculatorDDT(unittest.TestCase):

    def setUp(self):
        self.calc = TriangleCalculator()

    def test_triangle_types_from_file(self):
        """Позитивные и граничные наборы из внешнего файла."""
        for a, b, c, expected in triangle_cases():
            with self.subTest(a=a, b=b, c=c):
                self.assertEqual(expected, self.calc.calculate(a, b, c)["type"])

    def test_non_numeric_inputs_return_empty_type(self):
        """Негативные наборы отдельно от позитивных."""
        for raw in ("abc", "", None):
            with self.subTest(raw=raw):
                result = self.calc.calculate(raw, 4, 5)
                self.assertEqual("", result["type"])
                self.assertIsNotNone(result["error"])


if __name__ == "__main__":
    unittest.main()
