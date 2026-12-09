"""
DDT для парсера: наборы данных в tests/fixtures/cases.json,
HTML-слепки в tests/fixtures/*.html. Тестовый код при добавлении кейсов не меняется.
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.parser import ForumParser

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def parser_cases(path=FIXTURES / "cases.json"):
    """Генератор наборов: (имя фикстуры, html, ожидаемый результат)."""
    for case in json.loads(path.read_text(encoding="utf-8")):
        html = (FIXTURES / case["fixture"]).read_text(encoding="utf-8")
        yield case["fixture"], html, case["expected"]


class TestParserDDT(unittest.TestCase):

    def setUp(self):
        self.parser = ForumParser()

    def test_parse_html_from_fixtures(self):
        for name, html, expected in parser_cases():
            with self.subTest(fixture=name):
                self.assertEqual(expected, self.parser.parse_html(html))


if __name__ == "__main__":
    unittest.main()
