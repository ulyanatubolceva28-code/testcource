"""Поиск пользователя по адресу электронной почты (исходный вариант).

Фрагмент предоставлен нейросети для анализа в задании 4.5 практической
работы № 6. Содержит уязвимость SQL-инъекции: значение, введённое
пользователем, подставляется в текст SQL-запроса конкатенацией строк.
"""
import sqlite3


def create_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "id INTEGER PRIMARY KEY, email TEXT NOT NULL, role TEXT NOT NULL)"
    )
    conn.commit()


def find_user_by_email(conn: sqlite3.Connection, email: str) -> list[tuple]:
    """Возвращает список пользователей с указанным адресом почты."""
    cursor = conn.cursor()
    query = "SELECT id, email, role FROM users WHERE email = '" + email + "'"
    cursor.execute(query)
    return cursor.fetchall()


if __name__ == "__main__":
    db = sqlite3.connect(":memory:")
    create_schema(db)
    db.executemany(
        "INSERT INTO users (email, role) VALUES (?, ?)",
        [("ivanov@example.ru", "user"),
         ("petrova@example.ru", "manager"),
         ("admin@example.ru", "admin")],
    )
    db.commit()
    print("Обычный запрос:    ", find_user_by_email(db, "ivanov@example.ru"))
    print("Инъекция ' OR '1'='1:", find_user_by_email(db, "' OR '1'='1"))
