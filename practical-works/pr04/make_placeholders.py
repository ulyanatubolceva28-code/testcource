#!/usr/bin/env python3
"""Заготовки для скриншотов отчёта по практической работе № 4.

Скрипт рисует рамки-заполнители с перечнем того, что должно быть
зафиксировано на снимке экрана. После самостоятельного воспроизведения
дефектов файлы img/placeholder_shot*.png заменяются реальными скриншотами
(например: img/shot1.png), а ссылки в отчёте — обновляются.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

plt.rcParams["font.family"] = "DejaVu Sans"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "img")
os.makedirs(OUT, exist_ok=True)

SHOTS = [
    ("placeholder_shot.png", 12.0, 7.0, "СКРИНШОТ 1",
     "Страница https://www.omnicalculator.com/health/bmi\n"
     "Вес — 70, Рост — 0\n"
     "Результат в поле «BMI value» — «∞», сообщение об ошибке отсутствует"),
    ("placeholder_shot2.png", 12.0, 7.0, "СКРИНШОТ 2",
     "То же поле при значении «Рост — 1»:\n"
     "результат ИМТ 700 000, предупреждение не выводится\n"
     "(подтверждение системного характера дефекта)"),
    ("placeholder_shot3.png", 7.5, 9.0, "СКРИНШОТ 3",
     "Эмуляция мобильного устройства, 360 × 800 px:\n"
     "в поле «Рост» значение 175,\n"
     "подпись «cm» наложена на число"),
    ("placeholder_shot4.png", 12.0, 7.0, "СКРИНШОТ 4",
     "Тот же блок при ширине 1920 px:\n"
     "корректное отображение подписи единицы измерения"),
]


def make(name, w, h, title, body):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#F4F6F8")
    ax.add_patch(Rectangle((0.15, 0.15), w - 0.3, h - 0.3, facecolor="white",
                           edgecolor="#B8BFC7", lw=1.6, ls=(0, (6, 4))))
    box_w, box_h = w - 1.2, h * 0.62
    ax.add_patch(FancyBboxPatch((0.6, (h - box_h) / 2 - 0.2), box_w, box_h,
                                boxstyle="round,pad=0.12", facecolor="#FBFCFD",
                                edgecolor="#C9D1D9", lw=1.2))
    ax.text(w / 2, (h + box_h) / 2 - 0.55, title, ha="center", va="center",
            fontsize=15, color="#8A929B", fontweight="bold")
    ax.text(w / 2, h / 2 - 0.15, body, ha="center", va="center", fontsize=11.5,
            color="#5B6470", linespacing=1.6)
    ax.text(w / 2, 0.55, "Вставьте сюда собственный скриншот",
            ha="center", va="center", fontsize=10.5, color="#A6ADB5", style="italic")
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(os.path.join(OUT, name), dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("  ", os.path.join(OUT, name))


if __name__ == "__main__":
    print("Заготовки скриншотов:")
    for args in SHOTS:
        make(*args)
