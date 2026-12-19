"""Поиск пользователя по адресу электронной почты (исправленный вариант).

Исправление предложено нейросетью по результатам анализа исходного кода:
переход к параметризованному запросу, нормализация значения и ограничение
выборки. Проверяется тестом test_user_search.py.
"""
import re
import sqlite3

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


class ValidationError(ValueError):
    """Некорректный адрес электронной почты."""


def create_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "id INTEGER PRIMARY KEY, email TEXT NOT NULL, role TEXT NOT NULL)"
    )
    conn.commit()


def normalize_email(email: str) -> str:
    value = (email or "").strip().lower()
    if not EMAIL_RE.match(value):
        raise ValidationError(f"Некорректный адрес электронной почты: {email!r}")
    return value


def find_user_by_email(conn: sqlite3.Connection, email: str) -> list[tuple]:
    """Возвращает список пользователей с указанным адресом почты.

    Значение передаётся как параметр запроса, поэтому специальные символы
    не влияют на структуру SQL-выражения.
    """
    value = normalize_email(email)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, email, role FROM users WHERE email = ? LIMIT 1", (value,)
    )
    return cursor.fetchall()
