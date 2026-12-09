"""Класс вычислений: определение типа треугольника по трём сторонам."""

import math
import logging

logger = logging.getLogger(__name__)


class TriangleCalculator:
    """
    Класс вычислений/валидации.
    Метод calculate() принимает три стороны и возвращает словарь с результатом.
    """

    EPS = 1e-9  # ИСПРАВЛЕНО: единый допуск для проверки и классификации

    def calculate(self, a, b, c) -> dict:
        """
        Returns:
            dict с ключами "type", "error", "vertices"
        """
        logger.debug("Вычисление для сторон: %s, %s, %s", a, b, c)

        values = self._to_float(a), self._to_float(b), self._to_float(c)
        if any(v is None for v in values):
            logger.error("Невалидные (нечисловые) данные: %s, %s, %s", a, b, c)
            return {
                "type": "",
                "error": "Невалидные (нечисловые) данные",
                "vertices": [(-2, -2), (-2, -2), (-2, -2)],
            }

        fa, fb, fc = values

        if any(v <= 0 or not math.isfinite(v) for v in values):
            logger.error("Ошибочные числовые данные: %s, %s, %s", a, b, c)
            return {
                "type": "не треугольник",
                "error": "Стороны должны быть положительными конечными числами",
                "vertices": [(-1, -1), (-1, -1), (-1, -1)],
            }

        if not self._is_triangle(fa, fb, fc):
            logger.warning("Стороны не образуют треугольник: %s, %s, %s", fa, fb, fc)
            return {
                "type": "не треугольник",
                "error": "Стороны не удовлетворяют неравенству треугольника",
                "vertices": [(-1, -1), (-1, -1), (-1, -1)],
            }

        tri_type = self._classify(fa, fb, fc)
        logger.info("Успех: %s, %s, %s -> '%s'", fa, fb, fc, tri_type)
        return {"type": tri_type, "error": None, "vertices": None}

    @staticmethod
    def _to_float(value):
        """Пытается преобразовать значение в float. Возвращает None при ошибке."""
        if value is None:
            return None
        try:
            return float(str(value).strip())
        except (ValueError, TypeError):
            return None

    @classmethod
    def _is_triangle(cls, a, b, c):
        """Неравенство треугольника с относительным допуском."""
        eps = cls.EPS * max(a, b, c)  # ИСПРАВЛЕНО: допуск масштабируется по сторонам
        return (a + b > c + eps) and (a + c > b + eps) and (b + c > a + eps)

    @classmethod
    def _classify(cls, a, b, c):
        """Классификация треугольника по трём сторонам."""
        eps = cls.EPS
        if abs(a - b) < eps and abs(b - c) < eps:
            return "равносторонний"
        if abs(a - b) < eps or abs(b - c) < eps or abs(a - c) < eps:
            return "равнобедренный"
        return "разносторонний"
