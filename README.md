# Лабораторная работа №6
## Автоматизированное UI-тестирование веб-приложений с использованием Page Object Model

Стек: Python 3, unittest, Selenium WebDriver 4, Chrome.
Стенд: Simple Calculator, развёрнутый на собственном сервере —
https://antibalanceflow.xyz/calculator/index.html

Оригинальный стенд globalsqa.com в сети колледжа недоступен, поэтому страница
развёрнута на своём VPS. Разметка и локаторы (`ng-model`, `ng-click`, `b.result`)
совпадают с оригиналом, адрес задаётся переменной окружения BASE_URL.

## Структура
```
pages/calculator_page.py   Page Object: приватные локаторы, бизнес-методы
tests/test_calculator.py   17 тестов, DDT + subTest
tests/cases.txt            тестовые данные для DDT
stand/index.html           копия стенда (развёрнута на VPS)
```

## Запуск
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m unittest discover -s tests -t . -v
```

## Переменные окружения
| Переменная | Назначение |
|---|---|
| `BASE_URL` | адрес стенда (по умолчанию — VPS по HTTPS) |
| `HEADLESS=1` | запуск без окна браузера |
| `CHROMEDRIVER` | путь к chromedriver.exe, если его нельзя скачать автоматически |

## Покрытие
Все операции (+, -, *, /, **), отрицательные числа, ноль, дробные значения,
деление на ноль, пустые поля, кнопки +1/-1, пересчёт при смене операции,
проверка строки выражения, DDT из внешнего файла.
Скриншоты упавших тестов сохраняются в `screenshots/`.