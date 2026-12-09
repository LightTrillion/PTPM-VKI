"""
Интеграционные тесты контроллера.

Реальные компоненты: TriangleCalculator (домен), TriangleDatabase (управляемая
внепроцессная зависимость -> проверяем состояние).
Заглушки: UserInterface (входные данные), ExternalService (неуправляемая
зависимость -> проверяем факт и параметры вызова).
"""

import unittest
import sys
import os
from unittest.mock import Mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from triangle_calculator import TriangleCalculator
from database import TriangleDatabase
from controller import Controller
from user_interface import UserInterface
from external_service import ExternalService


class TestController(unittest.TestCase):
    """Интеграционные тесты связки Controller + Calculator + Database + ExternalService."""

    def setUp(self):
        self.calculator = TriangleCalculator()
        self.database = TriangleDatabase(":memory:")
        self.ui = Mock(spec=UserInterface)
        self.external_service = Mock(spec=ExternalService)
        self.external_service.send.return_value = True
        self.controller = Controller(
            calculator=self.calculator,
            database=self.database,
            user_interface=self.ui,
            external_service=self.external_service,
        )

    def tearDown(self):
        self.database.close()

    def test_new_triangle_calculated_and_stored_in_db(self):
        """Самый длинный успешный путь: ввод -> вычисление -> запись в БД -> отправка."""
        self.ui.get_triangle_sides.return_value = ("3", "4", "5")

        result = self.controller.run()

        self.assertEqual(result["type"], "разносторонний")
        self.assertEqual(result["source"], "calculated")
        db_record = self.database.get_record(3.0, 4.0, 5.0)
        self.assertIsNotNone(db_record)
        self.assertEqual(db_record["triangle_type"], "разносторонний")
        self.external_service.send.assert_called_once()
        self.assertIn("разносторонний", self.external_service.send.call_args[0][0])

    def test_existing_triangle_taken_from_db(self):
        """Повторный ввод тех же сторон — результат берётся из БД."""
        self.database.add_record(1.0, 1.0, 1.0, "равносторонний", None)
        self.ui.get_triangle_sides.return_value = ("1", "1", "1")

        result = self.controller.run()

        self.assertEqual(result["type"], "равносторонний")
        self.assertEqual(result["source"], "database")
        self.external_service.send.assert_called_once()

    def test_invalid_input_returns_error_result(self):
        """Нечисловые данные — результат с ошибкой, он тоже отправляется."""
        self.ui.get_triangle_sides.return_value = ("abc", "4", "5")

        result = self.controller.run()

        self.assertEqual(result["type"], "")
        self.assertIsNotNone(result["error"])
        self.external_service.send.assert_called_once()
        self.assertIn("Ошибка", self.external_service.send.call_args[0][0])

    def test_not_a_triangle_sends_error_message_and_stores_error(self):
        """Пограничный случай: нарушено неравенство треугольника."""
        self.ui.get_triangle_sides.return_value = ("1", "1", "10")

        result = self.controller.run()

        self.assertEqual(result["type"], "не треугольник")
        self.assertEqual(result["source"], "calculated")
        self.external_service.send.assert_called_once()
        self.assertIn("Ошибка", self.external_service.send.call_args[0][0])
        db_record = self.database.get_record(1.0, 1.0, 10.0)
        self.assertIsNotNone(db_record)
        self.assertIsNotNone(db_record["error_message"])

    def test_not_a_triangle_from_db_without_error_sends_short_message(self):
        """Ветвь форматирования: тип 'не треугольник' без текста ошибки."""
        self.database.add_record(1.0, 1.0, 10.0, "не треугольник", None)
        self.ui.get_triangle_sides.return_value = ("1", "1", "10")

        result = self.controller.run()

        self.assertEqual(result["source"], "database")
        self.external_service.send.assert_called_once_with("Не треугольник")

    def test_external_service_called_with_correct_message(self):
        """Контракт межсистемного взаимодействия: текст сообщения."""
        self.ui.get_triangle_sides.return_value = ("3", "4", "5")

        self.controller.run()

        self.external_service.send.assert_called_once()
        sent_message = self.external_service.send.call_args[0][0]
        self.assertIn("Тип треугольника", sent_message)
        self.assertIn("разносторонний", sent_message)

    def test_ui_show_result_called(self):
        """Результат отображается пользователю через UI."""
        self.ui.get_triangle_sides.return_value = ("5", "5", "3")

        self.controller.run()

        self.ui.show_result.assert_called_once()
        self.assertEqual(self.ui.show_result.call_args[0][0]["type"], "равнобедренный")

    def test_send_failure_is_reported_in_result(self):
        """Отказ внешней зависимости не теряет данные и отражается в результате."""
        self.external_service.send.return_value = False
        self.ui.get_triangle_sides.return_value = ("3", "4", "5")

        result = self.controller.run()

        self.assertFalse(result["sent"])
        self.assertIsNotNone(self.database.get_record(3.0, 4.0, 5.0))


if __name__ == "__main__":
    unittest.main()
