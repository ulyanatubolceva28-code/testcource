#!/usr/bin/env python3
"""Заготовки скриншотов для отчёта по итоговой работе (ЭБС «Лань»).

Каждая заготовка — рамка с перечнем того, что должно быть видно на снимке.
После выполнения задания в своём аккаунте файлы img/placeholder_lan_*.png
заменяются реальными скриншотами с теми же именами.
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
    ("placeholder_lan_account.png", 12.0, 7.0, "СКРИНШОТ 1 — личный кабинет",
     "e.lanbook.com, вход выполнен\n"
     "в правом верхнем углу — имя учётной записи читателя,\n"
     "в профиле указано «СПбГЭТУ ЛЭТИ», кафедра и группа,\n"
     "видны разделы «Мои книги», «Закладки», «Цитаты»"),
    ("placeholder_lan_book.png", 12.0, 7.0, "СКРИНШОТ 2 — карточка издания",
     "Карточка учебного пособия Турнецкая Е. Л.,\n"
     "Аграновский А. В. «Программная инженерия.\n"
     "Тестирование и контроль качества программного\n"
     "обеспечения» (e.lanbook.com/book/455672), кнопка «Читать»"),
    ("placeholder_lan_reader.png", 12.0, 7.0, "СКРИНШОТ 3 — «Читалка»",
     "Открытое издание в среде «Читалка»:\n"
     "оглавление и номер страницы, текст раздела\n"
     "по теме варианта 19 «Исследовательское тестирование»"),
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
    box_h = h * 0.58
    ax.add_patch(FancyBboxPatch((0.6, (h - box_h) / 2 - 0.1), w - 1.2, box_h,
                                boxstyle="round,pad=0.12", facecolor="#FBFCFD",
                                edgecolor="#C9D1D9", lw=1.2))
    ax.text(w / 2, (h + box_h) / 2 - 0.55, title, ha="center", va="center",
            fontsize=14, color="#8A929B", fontweight="bold")
    ax.text(w / 2, h / 2 - 0.15, body, ha="center", va="center", fontsize=10.5,
            color="#5B6470", linespacing=1.6)
    ax.text(w / 2, 0.55, "Вставьте сюда собственный скриншот",
            ha="center", va="center", fontsize=10.5, color="#A6ADB5", style="italic")
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(os.path.join(OUT, name), dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("  ", os.path.join(OUT, name))


for shot in SHOTS:
    make(*shot)
