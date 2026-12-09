"""
Пограничные случаи и ветви, не покрытые основными тестами:
отказ транспорта SMTP-имитации и все ветви вывода ConsoleUI.
"""

import unittest
import sys
import os
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from user_interface import ConsoleUI
from external_service import EmailService


class TestEmailServiceFailure(unittest.TestCase):

    def test_send_returns_false_when_transport_fails(self):
        """Исключение внутри транспорта -> False, сообщение не считается отправленным."""
        service = EmailService()
        service.connect()
        with patch("external_service.time.sleep", side_effect=OSError("соединение разорвано")):
            self.assertFalse(service.send("сообщение"))
        self.assertEqual(service.get_sent_messages(), [])


class TestConsoleUIOutput(unittest.TestCase):

    def setUp(self):
        self.ui = ConsoleUI()

    @staticmethod
    def _printed(mock_print):
        return " | ".join(str(call[0][0]) for call in mock_print.call_args_list)

    @patch("builtins.print")
    def test_show_result_prints_error_type_and_vertices(self, mock_print):
        self.ui.show_result({
            "type": "не треугольник",
            "error": "Стороны не образуют треугольник",
            "vertices": [(-1, -1)] * 3,
        })
        text = self._printed(mock_print)
        self.assertIn("Ошибка", text)
        self.assertIn("не треугольник", text)
        self.assertIn("Вершины", text)

    @patch("builtins.print")
    def test_show_result_reports_undefined_type(self, mock_print):
        self.ui.show_result({"type": "", "error": None, "vertices": None})
        self.assertIn("Тип не определён", self._printed(mock_print))

    @patch("builtins.print")
    def test_show_result_without_error_prints_only_type(self, mock_print):
        self.ui.show_result({"type": "равносторонний", "error": None, "vertices": None})
        mock_print.assert_called_once()
        self.assertIn("равносторонний", self._printed(mock_print))


if __name__ == "__main__":
    unittest.main()
