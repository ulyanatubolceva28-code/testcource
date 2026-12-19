#!/usr/bin/env python3
"""Построение UML-диаграмм прецедентов для практической работы № 3.

Скрипт формирует:
  img/uml_full.png     — полная диаграмма прецедентов для офиса продаж;
  img/uml_pay.png      — фрагмент диаграммы для варианта использования «Принять оплату»;
  img/uml_order.png    — фрагмент диаграммы для варианта использования «Заказать товар».
Запуск:  python3 make_diagrams.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle

plt.rcParams["font.family"] = "DejaVu Sans"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "img")
os.makedirs(OUT, exist_ok=True)

INK = "#1a1a1a"
GREY = "#595959"


# --------------------------------------------------------------- примитивы
def actor(ax, x, y, name, s=1.0, label_side="left"):
    """Фигурка актора (голова, туловище, руки, ноги) с подписью сбоку."""
    r = 0.15 * s
    head_y = y + 0.55 * s
    ax.add_patch(plt.Circle((x, head_y), r, fill=False, lw=1.5, ec=INK))
    body_top = head_y - r
    hip = y + 0.10 * s
    ax.plot([x, x], [body_top, hip], color=INK, lw=1.5)
    ax.plot([x - 0.28 * s, x + 0.28 * s],
            [body_top - 0.16 * s, body_top - 0.16 * s], color=INK, lw=1.5)
    ax.plot([x, x - 0.24 * s], [hip, hip - 0.28 * s], color=INK, lw=1.5)
    ax.plot([x, x + 0.24 * s], [hip, hip - 0.28 * s], color=INK, lw=1.5)
    if label_side == "left":
        ax.text(x - 0.42 * s, y + 0.30 * s, name, ha="right", va="center",
                fontsize=11, color=INK, linespacing=1.25)
    else:
        ax.text(x, y - 0.45 * s, name, ha="center", va="top", fontsize=11,
                color=INK, linespacing=1.25)


def usecase(ax, x, y, label, w=3.3, h=0.95, fs=11):
    ax.add_patch(Ellipse((x, y), w, h, facecolor="white", edgecolor=INK, lw=1.5, zorder=3))
    ax.text(x, y, label, ha="center", va="center", fontsize=fs, color=INK,
            linespacing=1.25, zorder=4)


def link(ax, p1, p2, lw=1.3, ls="-"):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=INK, lw=lw, ls=ls,
            solid_capstyle="round", zorder=2)


def head(ax, tip, frm, size=0.24, filled=True):
    """Стрелка отношения include/extend в точке tip (направление frm -> tip)."""
    dx, dy = tip[0] - frm[0], tip[1] - frm[1]
    n = (dx ** 2 + dy ** 2) ** 0.5 or 1
    ux, uy = dx / n, dy / n
    px, py = -uy * size * 0.42, ux * size * 0.42
    base = (tip[0] - ux * size, tip[1] - uy * size)
    ax.add_patch(Polygon([tip, (base[0] + px, base[1] + py), (base[0] - px, base[1] - py)],
                         closed=True, facecolor=INK if filled else "white",
                         edgecolor=INK, lw=1.2, zorder=5))


def label(ax, x, y, text, fs=10):
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK, zorder=6,
            bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none"))


def dashed_arrow(ax, points, text=None, tx=None, ty=None):
    """Пунктирная ломаная (отношение include/extend) со стрелкой на конце."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    ax.plot(xs, ys, color=INK, lw=1.3, ls=(0, (5, 3)), zorder=2)
    head(ax, points[-1], points[-2])
    if text:
        label(ax, tx, ty, text)


def generalization(ax, p1, p2, s=1.0):
    """Обобщение: линия с полым треугольником у родителя (точка p2)."""
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    n = (dx ** 2 + dy ** 2) ** 0.5 or 1
    ux, uy = dx / n, dy / n
    size = 0.36 * s
    base = (p2[0] - ux * size, p2[1] - uy * size)
    ax.plot([p1[0], base[0]], [p1[1], base[1]], color=INK, lw=1.4, zorder=2)
    perp = (-uy * size * 0.55, ux * size * 0.55)
    ax.add_patch(Polygon([p2, (base[0] + perp[0], base[1] + perp[1]),
                          (base[0] - perp[0], base[1] - perp[1])],
                         closed=True, facecolor="white", edgecolor=INK, lw=1.4, zorder=3))


def boundary(ax, x0, y0, x1, y1, title):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, lw=1.5, ec=GREY, zorder=1))
    ax.text(x0 + 0.22, y1 - 0.18, title, ha="left", va="top", fontsize=11.5, color=GREY,
            style="italic")


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=200, facecolor="white", bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("  ", path)


# ------------------------------------------------- 1. Полная диаграмма прецедентов
def full_diagram():
    W, H = 13.4, 12.0
    fig, ax = canvas(W, H)
    boundary(ax, 4.65, 0.40, 12.95, 11.60, "Офис продаж")

    X = 8.60                 # вертикальная ось прецедентов
    pay, receipt = 10.95, 9.65
    auth = 8.30
    order_doc, order_goods, stock = 7.20, 5.95, 4.50
    report, sales, profit = 3.30, 2.15, 1.00
    hw, hh = 1.65, 0.475     # полуоси эллипсов по умолчанию

    usecase(ax, X, pay, "Принять оплату")
    usecase(ax, X, receipt, "Распечатать чек")
    usecase(ax, X, auth, "Аутентификация")
    usecase(ax, X, order_doc, "Оформить заявку")
    usecase(ax, X, order_goods, "Заказать товар")
    usecase(ax, X, stock, "Увеличить количество\nтовара на складе", w=4.1, h=1.05)
    usecase(ax, X, report, "Построить отчёт")
    usecase(ax, X, sales, "Посмотреть отчёт\nо продажах", w=3.7, h=1.05, fs=10.5)
    usecase(ax, X, profit, "Посмотреть отчёт\nо прибыли", w=3.7, h=1.05, fs=10.5)

    # акторы
    AX = 2.95
    actor(ax, AX, 10.20, "Кассир")
    actor(ax, AX, 8.30, "Пользователь")
    actor(ax, AX, 5.15, "Менеджер\nпо продажам")

    # обобщение акторов
    generalization(ax, (AX, 9.95), (AX, 9.00))
    generalization(ax, (AX, 5.85), (AX, 8.12))

    # ассоциации «актор — прецедент»
    link(ax, (AX + 0.30, 10.35), (X - hw, pay + 0.10))
    link(ax, (AX + 0.30, 10.05), (X - hw, receipt))
    link(ax, (AX + 0.30, 8.30), (X - hw, auth))
    link(ax, (AX + 0.30, 5.32), (X - hw, order_doc - 0.05))
    link(ax, (AX + 0.30, 5.15), (X - hw, order_goods - 0.10))
    link(ax, (AX + 0.30, 4.98), (X - hw, report - 0.10))

    # «include»: Заказать товар -> Увеличить количество товара на складе
    dashed_arrow(ax, [(X, order_goods - hh), (X, stock + 0.525)],
                 "«include»", X + 1.30, (order_goods + stock) / 2)

    # «extend»: варианты просмотра отчётов расширяют «Построить отчёт»
    dashed_arrow(ax, [(X + 1.85, sales), (X + 1.85, 2.92), (X + 0.89, 2.92)],
                 "«extend»", X + 1.45, 2.52)
    dashed_arrow(ax, [(X + 1.85, profit), (X + 2.50, profit), (X + 2.50, 3.25),
                      (X + 1.62, 3.25)],
                 "«extend»", X + 2.95, 1.95)

    save(fig, "uml_full.png")


# ---------------------------------------- 2. Фрагмент для «Принять оплату»
def pay_fragment():
    W, H = 7.4, 3.3
    fig, ax = canvas(W, H)
    boundary(ax, 2.25, 0.35, 7.10, 3.00, "Офис продаж")
    actor(ax, 0.95, 1.90, "Кассир", 0.95, label_side="left")
    usecase(ax, 4.85, 2.15, "Принять оплату", w=3.4, h=1.1, fs=11)
    usecase(ax, 4.85, 1.00, "Распечатать чек", w=3.4, h=1.1, fs=11)
    link(ax, (1.28, 2.12), (3.15, 2.16))
    link(ax, (1.28, 2.02), (3.15, 1.12))
    save(fig, "uml_pay.png")


# ---------------------------------------- 3. Фрагмент для «Заказать товар»
def order_fragment():
    W, H = 7.8, 3.9
    fig, ax = canvas(W, H)
    boundary(ax, 2.55, 0.35, 7.45, 3.60, "Офис продаж")
    actor(ax, 1.10, 2.20, "Менеджер\nпо продажам", 0.95, label_side="left")
    usecase(ax, 5.15, 2.50, "Заказать товар", w=3.5, h=1.1, fs=11)
    usecase(ax, 5.30, 1.05, "Увеличить количество\nтовара на складе",
            w=4.0, h=1.1, fs=10)
    link(ax, (1.43, 2.50), (3.40, 2.50))
    dashed_arrow(ax, [(5.15, 1.95), (5.28, 1.60)], "«include»", 6.85, 1.78)
    save(fig, "uml_order.png")


if __name__ == "__main__":
    print("Построение диаграмм:")
    full_diagram()
    pay_fragment()
    order_fragment()
