"""
Тесты ForumParser.

parse_html    — чистая логика (проверка выходных данных), сеть не используется.
fetch/parse_page — HTTP подменён заглушкой Mock(spec=requests.Response).
save_to_db    — с реальным репозиторием (состояние) и с моком (взаимодействия).
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import requests

from src.parser import ForumParser
from src.database import DatabaseRepository

FIXTURES = Path(__file__).resolve().parent / "fixtures"
URL = "https://example.org/topic"


class TestForumParser(unittest.TestCase):

    def setUp(self):
        """HTML-слепок читается из фикстуры: тесты детерминированы и офлайновы."""
        self.html = (FIXTURES / "sample_forum.html").read_text(encoding="utf-8")
        self.parser = ForumParser()

    def _response(self, html=None, error=None):
        """Стаб HTTP-ответа с контрактом requests.Response."""
        response = Mock(spec=requests.Response)
        response.status_code = 200 if error is None else 404
        response.text = self.html if html is None else html
        if error is not None:
            response.raise_for_status.side_effect = error
        return response

    # --- parse_html: чистая логика, без сети ---

    def test_parse_html_extracts_all_valid_comments(self):
        """Извлекаются id, логин и текст с сохранением HTML-разметки."""
        data = self.parser.parse_html(self.html)
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0], {"id": 101, "name": "alice", "message": "<p>Hello <b>world</b></p>"})
        self.assertEqual(data[1], {"id": 102, "name": "bob", "message": "Second comment"})

    def test_parse_html_skips_non_numeric_id(self):
        """Блок с data-id='not-an-int' пропускается, парсер не падает."""
        data = self.parser.parse_html(self.html)
        self.assertEqual([item["id"] for item in data], [101, 102])

    def test_parse_html_empty_page_returns_empty_list(self):
        """На странице без комментариев возвращается пустой список."""
        self.assertEqual(self.parser.parse_html("<html><body></body></html>"), [])

    def test_parse_html_skips_blocks_without_id_author_or_message(self):
        """Пропуск блоков без data-id, без автора и без сообщения."""
        html = (FIXTURES / "broken_blocks.html").read_text(encoding="utf-8")
        self.assertEqual(self.parser.parse_html(html),
                         [{"id": 203, "name": "ok", "message": "Valid one"}])

    # --- fetch_page / parse_page: HTTP подменён заглушкой ---

    def test_parse_page_requests_url_with_timeout_and_parses(self):
        """Контракт обращения к внешней системе: URL + таймаут + обработка статуса."""
        response = self._response()
        with patch.object(self.parser.session, "get", return_value=response) as mock_get:
            data = self.parser.parse_page(URL)
        mock_get.assert_called_once_with(URL, timeout=10)
        response.raise_for_status.assert_called_once()
        self.assertEqual(len(data), 2)

    def test_fetch_page_raises_on_http_error(self):
        """HTTP 404 приводит к requests.HTTPError."""
        response = self._response(error=requests.HTTPError("404 Not Found"))
        with patch.object(self.parser.session, "get", return_value=response):
            with self.assertRaises(requests.HTTPError):
                self.parser.fetch_page(URL)

    def test_fetch_page_propagates_timeout(self):
        """Таймаут сети пробрасывается наверх."""
        with patch.object(self.parser.session, "get", side_effect=requests.Timeout("timeout")):
            with self.assertRaises(requests.Timeout):
                self.parser.fetch_page(URL)

    # --- save_to_db: реальная БД (проверка состояния) ---

    def test_save_to_db_inserts_new_and_updates_existing(self):
        """Первый обход добавляет записи, повторный — обновляет message (upsert)."""
        repo = DatabaseRepository(":memory:")
        self.addCleanup(repo.close)
        data = self.parser.parse_html(self.html)

        self.assertEqual(self.parser.save_to_db(data, repo), 2)
        changed = [{"id": 101, "name": "alice", "message": "edited"}]
        self.assertEqual(self.parser.save_to_db(changed, repo), 1)

        self.assertEqual(repo.get_by_id(101)["message"], "edited")
        self.assertEqual(len(repo.get_by_name("alice")), 1)

    # --- save_to_db: мок репозитория (проверка взаимодействий) ---

    def test_save_to_db_calls_repository_add_for_new_item(self):
        """Для нового id вызывается add, update не вызывается."""
        repo = Mock(spec=DatabaseRepository)
        repo.get_by_id.return_value = None

        count = self.parser.save_to_db([{"id": 7, "name": "u", "message": "m"}], repo)

        self.assertEqual(count, 1)
        repo.add.assert_called_once_with(7, "u", "m")
        repo.update.assert_not_called()

    def test_save_to_db_calls_repository_update_for_existing_item(self):
        """Для существующего id вызывается update, add не вызывается."""
        repo = Mock(spec=DatabaseRepository)
        repo.get_by_id.return_value = {"id": 101, "name": "alice", "message": "old"}

        count = self.parser.save_to_db([{"id": 101, "name": "alice", "message": "new"}], repo)

        self.assertEqual(count, 1)
        repo.update.assert_called_once_with(101, "new")
        repo.add.assert_not_called()

    def test_save_to_db_skips_incomplete_items(self):
        """Неполные записи пропускаются, репозиторий не вызывается."""
        repo = Mock(spec=DatabaseRepository)
        broken = [
            {"id": None, "name": "u", "message": "m"},
            {"name": "u", "message": "m"},
            {"id": 5, "name": None, "message": "m"},
            {"id": 6, "name": "u", "message": None},
        ]

        self.assertEqual(self.parser.save_to_db(broken, repo), 0)
        repo.add.assert_not_called()
        repo.update.assert_not_called()

    # --- сквозной путь: fetch -> parse -> save ---

    def test_full_pipeline_fetch_parse_save(self):
        """Самый длинный путь: сеть (мок) -> парсинг -> реальная БД (состояние)."""
        repo = DatabaseRepository(":memory:")
        self.addCleanup(repo.close)
        response = self._response()

        with patch.object(self.parser.session, "get", return_value=response) as mock_get:
            data = self.parser.parse_page(URL)
        saved = self.parser.save_to_db(data, repo)

        self.assertEqual(saved, 2)
        self.assertEqual(repo.get_by_id(101)["name"], "alice")
        self.assertEqual(repo.get_by_id(102)["message"], "Second comment")
        self.assertEqual(len(repo.get_by_name("alice")), 1)
        mock_get.assert_called_once_with(URL, timeout=10)


if __name__ == "__main__":
    unittest.main()
