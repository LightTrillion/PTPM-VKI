"""Page Object калькулятора. Локаторы приватные, драйвер наружу не отдаётся."""

import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait

# Стенд лежит на VPS и открывается по HTTPS из сети колледжа.
BASE_URL = os.getenv("BASE_URL", "https://antibalanceflow.xyz/calculator/index.html")


class CalculatorPage:
    URL = BASE_URL

    def __init__(self, driver):
        self._driver = driver
        self._wait = WebDriverWait(driver, 15)
        self._first_number = (By.CSS_SELECTOR, "input[ng-model='a']")
        self._second_number = (By.CSS_SELECTOR, "input[ng-model='b']")
        self._operation = (By.CSS_SELECTOR, "select[ng-model='operation']")
        self._result = (By.CSS_SELECTOR, "b.result")

    def open(self):
        self._driver.get(self.URL)
        self._wait.until(EC.presence_of_element_located(self._first_number))
        return self

    def enter_first_number(self, number):
        field = self._wait.until(EC.visibility_of_element_located(self._first_number))
        field.clear()
        text = str(number)
        if text:
            field.send_keys(text)
        return self

    def enter_second_number(self, number):
        field = self._wait.until(EC.visibility_of_element_located(self._second_number))
        field.clear()
        text = str(number)
        if text:
            field.send_keys(text)
        return self

    def select_operation(self, operation):
        element = self._wait.until(EC.element_to_be_clickable(self._operation))
        Select(element).select_by_value(operation)
        return self

    def increment_first_number(self):
        return self._click_button("inca")

    def decrement_first_number(self):
        return self._click_button("deca")

    def increment_second_number(self):
        return self._click_button("incb")

    def decrement_second_number(self):
        return self._click_button("decb")

    def get_result(self):
        text = self._wait.until(lambda d: d.find_element(*self._result).text)
        if "=" not in text:
            return ""
        return text.rsplit("=", 1)[1].strip()

    def get_expression(self):
        return self._wait.until(EC.visibility_of_element_located(self._result)).text.strip()

    def calculate(self, first_number, second_number, operation):
        self.enter_first_number(first_number)
        self.enter_second_number(second_number)
        self.select_operation(operation)
        return self.get_result()

    def _click_button(self, angular_action):
        locator = (By.XPATH, f"//button[@ng-click='{angular_action}()']")
        self._wait.until(EC.element_to_be_clickable(locator)).click()
        return self