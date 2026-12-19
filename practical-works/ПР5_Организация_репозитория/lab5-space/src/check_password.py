"""Проверка пароля по требованиям к сложности.

Файл подготовлен при выполнении практической работы № 5
«Организация репозитория в системе управления версиями Git».
Демонстрирует размещение кода программы в репозитории.
"""

MIN_LEN = 8


def check_password(password: str) -> list[str]:
    """Возвращает список нарушений требований к паролю."""
    errors = []
    if len(password) < MIN_LEN:
        errors.append(f"длина пароля меньше {MIN_LEN} символов")
    if not any(ch.isdigit() for ch in password):
        errors.append("нет ни одной цифры")
    if not any(ch.isupper() for ch in password):
        errors.append("нет заглавной буквы")
    if not any(not ch.isalnum() for ch in password):
        errors.append("нет специального символа")
    return errors


if __name__ == "__main__":
    for sample in ("qwerty", "Qwerty12", "Qwerty12!"):
        print(f"{sample:12} -> {check_password(sample) or 'пароль корректен'}")
