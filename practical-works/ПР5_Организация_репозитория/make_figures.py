#!/usr/bin/env python3
"""Иллюстрации к отчёту по практической работе № 5.

1. Схема ветвления проекта Space — воспроизводит вывод команды
   `git log --graph --oneline --all` демонстрационного репозитория
   (см. scripts/space_demo.sh и demo/transcript.txt).
2. Рамки-заготовки для скриншотов веб-интерфейса GitHub и доски Kaiten:
   после выполнения упражнений в своём аккаунте файлы img/placeholder_*.png
   заменяются реальными скриншотами, а ссылки в отчёте — обновляются.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

plt.rcParams["font.family"] = "DejaVu Sans"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "img")
os.makedirs(OUT, exist_ok=True)


# ------------------------------------------------------------ схема ветвления
def branch_scheme():
    """Схема ветвления проекта Space (соответствует выводу git log --graph --all)."""
    fig, ax = plt.subplots(figsize=(10.0, 4.9))
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 4.9)
    ax.set_aspect("equal")
    ax.axis("off")

    BLUE, GREEN, ORANGE, GREY = "#2F6FBA", "#2E8B57", "#B45F06", "#7A828C"
    L0, L1, L2 = 2.05, 3.05, 4.05           # дорожки: main, TretyaVetv, VtorayaVetv

    for y, name, color in ((L0, "main", BLUE), (L1, "TretyaVetv", GREEN),
                           (L2, "VtorayaVetv", ORANGE)):
        ax.text(0.15, y + 0.22, name, ha="left", va="bottom", fontsize=9.5,
                color=color, style="italic")

    A, B, C, D, E = (1.45, L0), (3.15, L0), (2.75, L1), (4.75, L0), (4.10, L2)

    def dot(pt, color):
        ax.add_patch(Circle(pt, 0.15, facecolor=color, edgecolor="white", lw=1.4, zorder=5))

    def seg(p1, p2, color, ls="-", lw=2.1):
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=lw, ls=ls, zorder=3)

    seg(A, B, BLUE)
    seg(B, D, BLUE)
    seg(A, (2.00, L0), BLUE)
    seg((2.00, L0), (2.00, L2), GREY, lw=1.6)          # точка ветвления от коммита A
    seg((2.00, L1), C, GREEN, ls=(0, (4, 3)))
    seg((2.00, L2), E, ORANGE, ls=(0, (4, 3)))
    seg(C, B, GREEN, ls=(0, (4, 3)))
    seg(E, D, ORANGE, ls=(0, (4, 3)))

    ax.annotate("", xy=(5.45, L0), xytext=(4.75, L0),
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.5))
    ax.text(5.55, L0, "HEAD → main", ha="left", va="center", fontsize=9, color=GREY)

    for pt, letter, color in ((A, "A", BLUE), (B, "B", BLUE), (C, "C", GREEN),
                              (D, "D", BLUE), (E, "E", ORANGE)):
        dot(pt, color)
        ax.text(pt[0], pt[1] + 0.30, letter, ha="center", va="bottom",
                fontsize=10, color=color, fontweight="bold")

    legend = [
        ("A", BLUE, "Добавление файлов проекта Space (README, план, скрипт)"),
        ("B", BLUE, "Merge pull request #1: слияние ветви TretyaVetv в main"),
        ("C", GREEN, "TretyaVetv: добавлен файл «Назначение_СКВ.txt»"),
        ("D", BLUE, "Merge pull request #2: слияние ветви VtorayaVetv в main"),
        ("E", ORANGE, "VtorayaVetv: добавлены схема ветвей и отчёт по лабораторной работе"),
    ]
    y = 1.55
    for letter, color, text in legend:
        ax.text(0.20, y, letter, ha="left", va="center", fontsize=9.5, color=color,
                fontweight="bold")
        ax.text(0.55, y, "— " + text, ha="left", va="center", fontsize=9.2, color="#333333")
        y -= 0.30

    fig.subplots_adjust(0.01, 0.01, 0.99, 0.99)
    path = os.path.join(OUT, "vetvi_shema.png")
    fig.savefig(path, dpi=200, facecolor="white", bbox_inches="tight", pad_inches=0.10)
    plt.close(fig)
    print("  ", path)


# ------------------------------------------------------------ заготовки скриншотов
SHOTS = [
    ("placeholder_kaiten.png", 9.0, 5.0, "СКРИНШОТ 1",
     "Доска проекта в Kaiten: колонки «Запланировано / В работе / Сделано»\n"
     "и карточки задач практической работы № 5"),
    ("placeholder_account.png", 9.0, 5.0, "СКРИНШОТ 2",
     "Профиль github.com/ulyanatubolceva28-code:\n"
     "имя аккаунта и календарь активности (Contribution activity)"),
    ("placeholder_main.png", 9.0, 5.0, "СКРИНШОТ 3",
     "Страница репозитория testcource, ветвь main:\n"
     "список файлов, описание репозитория, количество ветвей"),
    ("placeholder_branches.png", 9.0, 5.0, "СКРИНШОТ 4",
     "Вкладка Branches репозитория testcource:\n"
     "три ветви проекта (main, VtorayaVetv, TretyaVetv) и их коммиты"),
    ("placeholder_fork.png", 9.0, 5.0, "СКРИНШОТ 5",
     "Форк внешнего репозитория в рабочем пространстве:\n"
     "пометка «forked from …» и имя нового репозитория"),
]


def placeholder(name, w, h, title, body):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#F4F6F8")
    ax.add_patch(Rectangle((0.12, 0.12), w - 0.24, h - 0.24, facecolor="white",
                           edgecolor="#B8BFC7", lw=1.6, ls=(0, (6, 4))))
    ax.add_patch(FancyBboxPatch((0.5, h * 0.30), w - 1.0, h * 0.40,
                                boxstyle="round,pad=0.10", facecolor="#FBFCFD",
                                edgecolor="#C9D1D9", lw=1.2))
    ax.text(w / 2, h * 0.61, title, ha="center", va="center", fontsize=14,
            color="#8A929B", fontweight="bold")
    ax.text(w / 2, h * 0.50, body, ha="center", va="center", fontsize=10.5,
            color="#5B6470", linespacing=1.6)
    ax.text(w / 2, h * 0.22, "Вставьте сюда собственный скриншот",
            ha="center", va="center", fontsize=10, color="#A6ADB5", style="italic")
    fig.subplots_adjust(0, 0, 1, 1)
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("  ", path)


if __name__ == "__main__":
    print("Иллюстрации:")
    branch_scheme()
    for args in SHOTS:
        placeholder(*args)
