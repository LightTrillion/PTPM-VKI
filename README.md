# Лабораторная работа №5
## Автоматизированный сбор данных (парсинг) и тестирование на Python

### Модули
- `src/parser.py` — `ForumParser`: `fetch_page` (HTTP), `parse_html` (чистая логика),
  `parse_page` (склейка), `save_to_db` (upsert через репозиторий).
- `src/database.py` — `DatabaseRepository` (SQLite), валидация типов и длин,
  собственные исключения `DatabaseValidationError`, `CommentAlreadyExistsError`.

### Тесты
- `tests/test_parser.py` — юнит-тесты парсинга на фикстурах (без сети),
  HTTP подменён `Mock(spec=requests.Response)` через `patch.object`,
  `save_to_db` проверяется и с реальным репозиторием (состояние),
  и с `Mock(spec=DatabaseRepository)` (взаимодействия), плюс сквозной путь fetch -> parse -> save.
- `tests/test_parser_ddt.py` — DDT: `tests/fixtures/cases.json` + `subTest`.
- `tests/test_database.py` — CRUD, негативные кейсы, границы 256 / 8096 символов.

### Запуск
```bash
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
python -m unittest discover -s tests -t . -p "test_*.py" -v
pip install coverage
coverage run --branch --source=src -m unittest discover -s tests -t .
coverage report -m
coverage html
