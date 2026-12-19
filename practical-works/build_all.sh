#!/usr/bin/env bash
# Пересборка всех отчётов по практическим работам № 3–6.
# Каждая работа лежит в своей папке; скрипт обновляет иллюстрации и собирает DOCX.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

PR3="ПР3_Варианты_использования"
PR4="ПР4_Фиксация_дефекта"
PR5="ПР5_Организация_репозитория"
PR6="ПР6_ИИ_в_тестировании"

echo "== 1/5 Диаграммы UML (ПР3) =="
python3 "$PR3/make_diagrams.py"

echo "== 2/5 Заготовки скриншотов (ПР4) =="
python3 "$PR4/make_placeholders.py"

echo "== 3/5 Схема ветвей и доска Kaiten (ПР5) =="
python3 "$PR5/make_figures.py"

echo "== 4/5 Сборка отчётов в DOCX =="
for dir in "$PR3" "$PR4" "$PR5" "$PR6"; do
    python3 common/md2docx.py "$dir/"
done

echo "== 5/5 Проверка тестов из ПР6 =="
( cd "$PR6/code" && python3 -m pytest -q test_user_search.py | tail -2 )

echo "Готово: отчёты обновлены."
