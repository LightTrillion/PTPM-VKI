"""UI-тесты калькулятора. Все действия с браузером — только через Page Object."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

from pages.calculator_page import BASE_URL, CalculatorPage

CASES_FILE = Path(__file__).resolve().parent / "cases.txt"
SCREENSHOTS = Path(__file__).resolve().parents[1] / "screenshots"


def calculation_cases(path=CASES_FILE):
    """DDT: тестовые данные лежат вне тела теста, в tests/cases.txt."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            a, b, operation, expected = line.split(";")
            yield a, b, operation, expected


class CalculatorTests(unittest.TestCase):

    def setUp(self):
        options = Options()
        if os.getenv("HEADLESS", "0") == "1":
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,800")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        driver_path = os.getenv("CHROMEDRIVER")
        service = Service(executable_path=driver_path) if driver_path else Service()

        self.driver = webdriver.Chrome(options=options, service=service)
        self.driver.set_page_load_timeout(40)

        for attempt in range(2):
            try:
                self.calculator = CalculatorPage(self.driver).open()
                break
            except TimeoutException:
                if attempt == 1:
                    raise
                self.driver.refresh()

    def tearDown(self):
        self._screenshot_on_failure()
        self.driver.quit()

    def _test_failed(self):
        outcome = getattr(self, "_outcome", None)
        if outcome is None:
            return False
        result = getattr(outcome, "result", None)
        if result is not None:
            bad = list(result.failures) + list(result.errors)
            return any(case is self for case, _ in bad)
        return not getattr(outcome, "success", True)

    def _screenshot_on_failure(self):
        try:
            if not self._test_failed():
                return
            SCREENSHOTS.mkdir(exist_ok=True)
            self.driver.save_screenshot(str(SCREENSHOTS / (self.id().split(".")[-1] + ".png")))
        except Exception:
            pass

    def assert_calculation(self, a, b, operation, expected):
        actual = self.calculator.calculate(a, b, operation)
        self.assertEqual(expected, actual)

    @unittest.skipUnless(BASE_URL.startswith("https://"), "стенд открыт не по HTTPS")
    def test_stand_is_available_over_https(self):
        self.assertTrue(self.driver.current_url.startswith("https://"))
        self.assertIn("calculator", self.driver.current_url)

    def test_addition(self):
        self.assert_calculation(7, 5, "+", "12")

    def test_subtraction(self):
        self.assert_calculation(7, 5, "-", "2")

    def test_multiplication(self):
        self.assert_calculation(7, 5, "*", "35")

    def test_division(self):
        self.assert_calculation(20, 4, "/", "5")

    def test_power_operation(self):
        self.assert_calculation(2, 10, "**", "1024")

    def test_addition_with_negative_numbers(self):
        self.assert_calculation(-10, -5, "+", "-15")

    def test_subtraction_negative_result(self):
        self.assert_calculation(-3, 8, "-", "-11")

    def test_multiplication_by_zero(self):
        self.assert_calculation(123, 0, "*", "0")

    def test_decimal_calculation(self):
        self.assert_calculation(1.5, 2.25, "+", "3.75")

    def test_division_by_zero(self):
        self.assertEqual("Infinity", self.calculator.calculate(10, 0, "/"))

    def test_empty_fields_are_treated_as_zero(self):
        self.assert_calculation("", "", "+", "0")

    def test_first_number_increment_and_decrement_buttons(self):
        self.calculator.enter_first_number(0)
        self.calculator.increment_first_number()
        self.assertEqual("1", self.calculator.get_result())
        self.calculator.decrement_first_number()
        self.assertEqual("0", self.calculator.get_result())

    def test_second_number_increment_and_decrement_buttons(self):
        self.calculator.enter_second_number(0)
        self.calculator.increment_second_number()
        self.assertEqual("1", self.calculator.get_result())
        self.calculator.decrement_second_number()
        self.assertEqual("0", self.calculator.get_result())

    def test_result_recalculated_after_operation_change(self):
        self.assertEqual("4", self.calculator.calculate(8, 2, "/"))
        self.calculator.select_operation("*")
        self.assertEqual("16", self.calculator.get_result())

    def test_expression_contains_operands_and_result(self):
        self.calculator.calculate(7, 5, "+")
        self.assertEqual("7 + 5 = 12", self.calculator.get_expression())

    def test_calculations_from_file(self):
        for a, b, operation, expected in calculation_cases():
            with self.subTest(a=a, b=b, operation=operation):
                self.assert_calculation(a, b, operation, expected)


if __name__ == "__main__":
    unittest.main()