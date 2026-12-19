#!/usr/bin/env bash
# Пересборка всех отчётов по практическим работам № 3–6.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

echo "== 1/6 Диаграммы UML (ПР3) =="
python3 pr03/make_diagrams.py

echo "== 2/6 Заготовки скриншотов (ПР4) =="
python3 pr04/make_placeholders.py

echo "== 3/6 Схема ветвей и заготовки (ПР5) =="
python3 pr05/make_figures.py

echo "== 4/6 Заготовки диалогов с ИИ (ПР6) =="
python3 pr06/make_placeholders.py

echo "== 5/6 Сборка отчётов в DOCX =="
python3 common/md2docx.py pr03/
python3 common/md2docx.py pr04/
python3 common/md2docx.py pr05/
python3 common/md2docx.py pr06/

echo "== 6/6 Проверка тестов из ПР6 =="
( cd pr06/code && python3 -m pytest -q test_user_search.py | tail -2 )

echo "Готово: отчёты обновлены."
