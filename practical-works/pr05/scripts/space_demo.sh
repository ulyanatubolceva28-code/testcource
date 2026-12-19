#!/usr/bin/env bash
# Демонстрация упражнений практической работы № 5 «Организация репозитория в Git».
#
# Скрипт полностью повторяет действия, которые в отчёте выполняются в веб-интерфейсе
# GitHub (создание репозитория, трёх ветвей, коммитов, слияние через pull request,
# форк внешнего репозитория), но в командной строке — чтобы результат можно было
# воспроизвести и проверить.
#
# Запуск:  bash space_demo.sh [каталог]
# Результат: готовый репозиторий с тремя ветвями, журнал команд в transcript.txt
#            и git-бандл со всей историей (space-demo.bundle).
set -euo pipefail

DEMO_DIR="${1:-/tmp/space-demo}"
TRANSCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/demo/transcript.txt"
BUNDLE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/demo/space-demo.bundle"
mkdir -p "$(dirname "$TRANSCRIPT")"

run() {                       # выполняет команду и дублирует её в журнал
    echo "\$ $*" | tee -a "$TRANSCRIPT"
    eval "$@" 2>&1 | tee -a "$TRANSCRIPT"
    echo | tee -a "$TRANSCRIPT" >/dev/null
}

: > "$TRANSCRIPT"
rm -rf "$DEMO_DIR" && mkdir -p "$DEMO_DIR"
cd "$DEMO_DIR"

echo "===== УПРАЖНЕНИЕ 1. Создание репозитория и ветви main =====" | tee -a "$TRANSCRIPT"
run "git init -b main"
run 'git config user.name "Студент"'
run 'git config user.email "student@example.ru"'
run "git config core.quotepath false"

mkdir -p docs src
cat > README.md <<'EOF'
# Space — учебный проект по дисциплине «Программная инженерия»

Репозиторий создан при выполнении практической работы № 5
«Организация репозитория в системе управления версиями Git».

Структура проекта:
- README.md — описание проекта (Markdown);
- project-plan.txt — план работ (текстовый файл);
- src/check_password.py — скрипт проверки пароля (Python);
- docs/ — отчёты и графические материалы.
EOF

cat > project-plan.txt <<'EOF'
План работ над проектом Space
1. Создать репозиторий на GitHub и заполнить ветвь main.
2. Подготовить файлы разных форматов (txt, md, py, png).
3. Создать ветви VtorayaVetv и TretyaVetv.
4. Выполнить слияние ветвей через pull request.
5. Форкнуть внешний репозиторий в своё рабочее пространство.
EOF

cat > src/check_password.py <<'EOF'
"""Проверка пароля по требованиям практической работы № 5."""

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
    return errors


if __name__ == "__main__":
    for sample in ("qwerty", "Qwerty12", "12345678"):
        print(sample, "->", check_password(sample) or "пароль корректен")
EOF

run "git add ."
run 'git commit -m "Добавление файлов проекта Space (README, план, скрипт)"'
run "git log --oneline --decorate"

echo "===== УПРАЖНЕНИЕ 2. Вторая ветвь проекта =====" | tee -a "$TRANSCRIPT"
run "git switch -c VtorayaVetv"
# графический материал (PNG 1x1 подставлен, чтобы скрипт не зависел от библиотек)
base64 -d > docs/shema_vetvey.png <<'EOF'
iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmM
IQAAAABJRU5ErkJggg==
EOF
cat > docs/otchet_lab1.md <<'EOF'
# Отчёт по лабораторной работе № 1

Тема: организация репозитория в Git.
EOF
run "git add ."
run 'git commit -m "Вторая ветвь: добавлены схема ветвей и отчёт по лабораторной работе"'
run "git log --oneline -2"

echo "===== УПРАЖНЕНИЕ 3. Третья ветвь проекта =====" | tee -a "$TRANSCRIPT"
run "git switch main"
run "git switch -c TretyaVetv"
cat > "Назначение_СКВ.txt" <<'EOF'
GitHub — крупнейший веб-сервис для хостинга IT-проектов и их совместной разработки.
Веб-сервис основан на системе контроля версий Git. Ознакомиться с документацией
по работе с GitHub можно на сайте GitHub Help.
EOF
run "git add ."
run 'git commit -m "Третья ветвь: добавлен текстовый файл о назначении СКВ"'

echo "===== УПРАЖНЕНИЕ 4. Слияние ветвей (аналог pull request) =====" | tee -a "$TRANSCRIPT"
run "git switch main"
run 'git merge --no-ff TretyaVetv -m "Merge pull request #1 from TretyaVetv"'
run 'git merge --no-ff VtorayaVetv -m "Merge pull request #2 from VtorayaVetv"'
run "git log --graph --oneline --all --decorate"
run "git branch -vv"
run "git -c core.quotepath=false ls-tree -r --name-only main"
run "git -c core.quotepath=false ls-tree -r --name-only VtorayaVetv"

echo "===== УПРАЖНЕНИЕ 5. Форк внешнего репозитория =====" | tee -a "$TRANSCRIPT"
FORK_DIR="$(dirname "$DEMO_DIR")/fork-demo"
rm -rf "$FORK_DIR" && mkdir -p "$FORK_DIR" && cd "$FORK_DIR"
run "git clone https://github.com/octocat/Hello-World.git upstream"
run "git init --bare my-fork.git"
cd upstream
run "git remote add fork ../my-fork.git"
run "git push --mirror fork"
run "git --git-dir=../my-fork.git log --oneline -3"
cd "$FORK_DIR"
run "git clone my-fork.git Hello-World"
cd Hello-World
run "git remote -v"
run "git log --oneline -1"

echo "===== Экспорт истории: git-бандл со всеми ветвями =====" | tee -a "$TRANSCRIPT"
cd "$DEMO_DIR"
run "git bundle create space-demo.bundle --all"
cp space-demo.bundle "$BUNDLE"
run "git bundle verify space-demo.bundle"
run "git bundle list-heads space-demo.bundle"

echo "Готово. Журнал: $TRANSCRIPT"
echo "Бандл:  $BUNDLE"
echo "Проверка копии:  git clone space-demo.bundle space-demo-copy"
