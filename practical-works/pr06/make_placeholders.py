#!/usr/bin/env python3
"""Заготовки «скриншотов чата» для отчёта по практической работе № 6.

Каждая заготовка имитирует окно диалога с нейросетью и содержит тему запроса.
После выполнения запросов в своём аккаунте файлы img/chat_*.png заменяются
реальными скриншотами диалога; полный текст запросов и ответов приведён
в отчёте в текстовом виде (это разрешено методическими указаниями).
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

CHATS = [
    ("chat_1.png", "Запрос 4.1", "Генерация тестовых данных\nпо самостоятельно разработанному шаблону"),
    ("chat_2.png", "Запрос 4.2", "Определения из сферы тестирования:\n«белый ящик», фаззинг, попарное тестирование"),
    ("chat_3.png", "Запрос 4.3 (первый)", "Чек-лист для страницы «Корзина»\nинтернет-магазина"),
    ("chat_4.png", "Запрос 4.3 (второй)", "Тест-план тестирования мобильного\nприложения доставки"),
    ("chat_5.png", "Запрос 4.4", "Теоретический вопрос по техникам\nтестирования с вариантами ответов"),
    ("chat_6.png", "Запрос 4.5", "Анализ кода на SQL-инъекцию\nи генерация pytest-теста"),
]


def make(name, tag, body):
    w, h = 9.0, 4.6
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#EDF0F4")

    # окно чата
    ax.add_patch(FancyBboxPatch((0.25, 0.25), w - 0.5, h - 0.5,
                                boxstyle="round,pad=0.0,rounding_size=0.12",
                                facecolor="white", edgecolor="#C9D1D9", lw=1.4))
    ax.add_patch(Rectangle((0.25, h - 0.85), w - 0.5, 0.6, facecolor="#F3F5F8",
                           edgecolor="#C9D1D9", lw=1.2))
    for i, color in enumerate(("#E36A5B", "#E9B44C", "#6FBF73")):
        ax.add_patch(Circle((0.55 + i * 0.28, h - 0.55), 0.075, facecolor=color,
                            edgecolor="none"))
    ax.text(1.6, h - 0.55, "Диалог с нейросетью — " + tag, ha="left", va="center",
            fontsize=10, color="#5B6470")

    # «пузырь» запроса
    ax.add_patch(FancyBboxPatch((3.6, h - 2.35), 5.1, 1.15,
                                boxstyle="round,pad=0.06,rounding_size=0.16",
                                facecolor="#DCEBFF", edgecolor="#B7D3F5", lw=1.0))
    ax.text(6.15, h - 1.78, "Запрос пользователя", ha="center", va="center",
            fontsize=9.5, color="#3C6BA8")

    ax.text(0.65, h * 0.40, body, ha="left", va="center", fontsize=12.5,
            color="#4C5561", linespacing=1.6)
    ax.text(0.65, 0.62, "Вставьте скриншот ответа модели (полный текст приведён в отчёте)",
            ha="left", va="center", fontsize=9.5, color="#A6ADB5", style="italic")

    fig.subplots_adjust(0, 0, 1, 1)
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("  ", path)


if __name__ == "__main__":
    print("Заготовки скриншотов чата:")
    for args in CHATS:
        make(*args)
