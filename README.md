# Лабораторная работа №3
## Интеграционное тестирование проектов и работа с тестовыми заглушками

### Сценарий
Запросить у пользователя три стороны треугольника -> проверить наличие записи в БД ->
если записи нет, вычислить тип и сохранить -> отправить результат сторонней зависимости
(имитация SMTP) -> показать результат пользователю.

### Архитектура
| Модуль | Роль |
|---|---|
| `src/triangle_calculator.py` | слой предметной области, чистые вычисления |
| `src/database.py` | управляемая внепроцессная зависимость (SQLite) |
| `src/user_interface.py` | интерфейс пользователя (ABC + ConsoleUI) |
| `src/external_service.py` | неуправляемая зависимость (ABC + EmailService, имитация SMTP) |
| `src/controller.py` | сервис приложения: координирует сценарий |

### Что тестируется и как
- `tests/test_triangle_calculator.py`, `tests/test_calculator_ddt.py` — юнит-тесты домена,
  проверка выходных данных; DDT + `subTest`, данные в `tests/cases.txt`.
- `tests/test_database.py` — проверка состояния реальной БД в памяти (приватная зависимость).
- `tests/test_controller.py` — интеграционные тесты: реальные Calculator и Database,
  `Mock(spec=...)` для UI (входные данные) и ExternalService (проверка вызовов).
- `tests/test_full_integration.py` — сквозной тест на реальных объектах,
  подменены только `input()`/`print()`.
- `tests/test_edge_cases.py` — отказ транспорта и все ветви вывода UI.

### Изоляция зависимостей
Управляемая зависимость (БД) — реальный экземпляр `:memory:`, проверяется состояние.
Неуправляемая зависимость (SMTP) — мок, проверяется факт и параметры вызова.
Внутрисистемные взаимодействия (Controller -> Calculator) моками не проверяются.

### Запуск
```bash
python -m unittest discover -s tests -p "test_*.py" -v
pip install coverage
coverage run --branch --source=src -m unittest discover -s tests
coverage report -m
coverage html
