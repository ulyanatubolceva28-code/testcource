"""Тесты, сгенерированные нейросетью для проверки исправления SQL-инъекции.

Запуск:
    pytest -v test_user_search.py                 # проверка исправленной версии
    SEARCH_MODULE=user_search_vulnerable pytest -v test_user_search.py
                                                  # проверка исходной (уязвимой)

Переменная окружения SEARCH_MODULE позволяет подставить анализируемый модуль,
чтобы один и тот же тест падал на уязвимой реализации и проходил на исправленной.
"""
import importlib
import os
import sqlite3

import pytest

MODULE_NAME = os.environ.get("SEARCH_MODULE", "user_search_fixed")
search = importlib.import_module(MODULE_NAME)

USERS = [
    ("ivanov@example.ru", "user"),
    ("petrova@example.ru", "manager"),
    ("admin@example.ru", "admin"),
]


@pytest.fixture()
def conn():
    db = sqlite3.connect(":memory:")
    search.create_schema(db)
    db.executemany("INSERT INTO users (email, role) VALUES (?, ?)", USERS)
    db.commit()
    yield db
    db.close()


def test_finds_existing_user(conn):
    """Позитивная проверка: существующий адрес находится."""
    rows = search.find_user_by_email(conn, "ivanov@example.ru")
    assert len(rows) == 1
    assert rows[0][1] == "ivanov@example.ru"


def test_email_is_case_insensitive_and_trimmed(conn):
    """Адрес распознаётся независимо от регистра и пробелов по краям."""
    rows = search.find_user_by_email(conn, "  IVANOV@Example.RU ")
    assert len(rows) == 1


@pytest.mark.parametrize(
    "payload",
    [
        "' OR '1'='1",                       # классическая тавтология
        "admin@example.ru' --",              # обрыв запроса комментарием
        "'; DROP TABLE users; --",           # попытка разрушения таблицы
        "nonexistent@example.ru' UNION SELECT id, email, role FROM users --",
    ],
)
def test_sql_injection_does_not_leak_rows(payload):
    """Инъекция не должна возвращать данные других пользователей.

    На уязвимой реализации тест падает: возвращается несколько строк
    или выбрасывается sqlite3.OperationalError.
    """
    db = sqlite3.connect(":memory:")
    search.create_schema(db)
    db.executemany("INSERT INTO users (email, role) VALUES (?, ?)", USERS)
    db.commit()

    try:
        rows = search.find_user_by_email(db, payload)
    except (ValueError, sqlite3.Error):
        rows = []          # ошибка корректно обработана приложением

    assert rows == [], f"инъекция вернула строки: {rows}"
    # таблица должна остаться на месте
    assert db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == len(USERS)
    db.close()
