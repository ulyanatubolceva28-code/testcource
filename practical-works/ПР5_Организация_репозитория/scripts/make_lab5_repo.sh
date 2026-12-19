#!/usr/bin/env bash
# Сборка готового репозитория проекта Space для практической работы № 5.
#
# Что делает скрипт:
#   1. создаёт локальный репозиторий с ветвью main и файлами разных форматов;
#   2. создаёт ветви VtorayaVetv и TretyaVetv с дополнительными файлами;
#   3. выполняет слияние обеих ветвей в main (эквивалент двух pull request);
#   4. выгружает всю историю в git-бандл lab5-space.bundle.
#
# Запуск:  bash make_lab5_repo.sh [каталог]
# По умолчанию каталог — /tmp/lab5-space, бандл кладётся в ../demo/lab5-space.bundle
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$(cd "$HERE/../lab5-space" && pwd)"          # исходные файлы для ветвей
DEMO="$(cd "$HERE/../demo" && pwd)"
TARGET="${1:-/tmp/lab5-space}"

rm -rf "$TARGET"
mkdir -p "$TARGET"
cd "$TARGET"

git init -q -b main
git config user.name "Студент"
git config user.email "student@example.ru"
git config core.quotepath false

# --- ветвь main: файлы разных форматов (.md, .txt, .py, .docx)
mkdir -p src docs
cp "$SRC/README.md"               ./
cp "$SRC/project-plan.txt"        ./
cp "$SRC/src/check_password.py"   src/
cp "$SRC/docs/Отчёт_ЛР1.docx"     docs/
git add .
git commit -q -m "Добавление файлов проекта Space (README, план, скрипт, отчёт)"
echo "== main =="
git log --oneline --decorate

# --- ветвь VtorayaVetv: схема ветвления (PNG) и отчёт по лабораторной работе (MD)
git switch -q -c VtorayaVetv
cp "$SRC/ветвь_VtorayaVetv/docs/shema_vetvey.png" docs/
cp "$SRC/ветвь_VtorayaVetv/docs/otchet_lab1.md"   docs/
git add .
git commit -q -m "Вторая ветвь: добавлены схема ветвления проекта и отчёт по ЛР"
echo "== VtorayaVetv =="
git log --oneline -2

# --- ветвь TretyaVetv: текстовый файл о назначении СКВ
git switch -q main
git switch -q -c TretyaVetv
cp "$SRC/ветвь_TretyaVetv/Назначение_СКВ.txt" ./
git add .
git commit -q -m "Третья ветвь: добавлен текстовый файл о назначении СКВ"
echo "== TretyaVetv =="
git log --oneline -1

# --- слияние ветвей в main (эквивалент двух pull request)
git switch -q main
git merge -q --no-ff TretyaVetv -m "Merge pull request #1 from TretyaVetv"
git merge -q --no-ff VtorayaVetv -m "Merge pull request #2 from VtorayaVetv"
echo "== история после слияний =="
git log --graph --oneline --all --decorate
echo
echo "== ветви =="
git branch -vv
echo
echo "== файлы в main =="
git ls-files

# --- выгрузка истории в бандл (его можно склонировать и запушить на GitHub)
mkdir -p "$DEMO"
git bundle create "$DEMO/lab5-space.bundle" --all >/dev/null
echo
echo "Бандл: $DEMO/lab5-space.bundle"
echo "Готово. Репозиторий: $TARGET"
