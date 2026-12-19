#!/usr/bin/env python3
"""Доска проекта Space в стиле Kaiten для отчёта по практической работе № 5.

Рисуется программно (PIL), чтобы текст был чётким и совпадал с таблицей 1 отчёта.
Результат: img/placeholder_kaiten.png
"""
from __future__ import annotations

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "img", "placeholder_kaiten.png")

FONT_DIR = "/usr/local/lib/python3.11/dist-packages/matplotlib/mpl-data/fonts/ttf"
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

W, H = 1600, 1120   # H уточняется при раскладке (см. main)
BG = (239, 237, 238)
PANEL = (255, 255, 255)
COL_BG = (251, 251, 250)
CARD = (255, 255, 255)
BORDER = (231, 229, 231)
INK = (43, 43, 43)
MUTED = (139, 139, 139)
BADGE = (140, 140, 140)
PILL_BORDER = (223, 221, 222)
AVATAR_BG = (232, 223, 240)
AVATAR_FG = (140, 107, 168)

F_TITLE = ImageFont.truetype(BOLD, 27)
F_SUB = ImageFont.truetype(REG, 16)
F_HEAD = ImageFont.truetype(BOLD, 21)
F_BADGE = ImageFont.truetype(BOLD, 15)
F_CARD = ImageFont.truetype(REG, 16)
F_META = ImageFont.truetype(REG, 13)
F_HASH = ImageFont.truetype(REG, 12)
F_TINY = ImageFont.truetype(REG, 14)


def wrap(text: str, font: ImageFont.FreeTypeFont, width: float) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        probe = f"{cur} {w}".strip()
        if font.getlength(probe) <= width or not cur:
            cur = probe
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def calendar_icon(d: ImageDraw.ImageDraw, x: float, y: float, color=MUTED) -> None:
    d.rounded_rectangle([x, y + 2, x + 14, y + 14], radius=2, outline=color, width=1)
    d.line([x, y + 6, x + 14, y + 6], fill=color, width=1)
    d.line([x + 4, y, x + 4, y + 3], fill=color, width=1)
    d.line([x + 10, y, x + 10, y + 3], fill=color, width=1)


def comment_icon(d: ImageDraw.ImageDraw, x: float, y: float, color=MUTED) -> None:
    d.rounded_rectangle([x, y, x + 15, y + 11], radius=3, outline=color, width=1)
    d.polygon([(x + 4, y + 11), (x + 9, y + 11), (x + 5, y + 15)], fill=color)


def dashed_plus(d: ImageDraw.ImageDraw, x: float, y: float) -> None:
    d.line([x, y + 6, x + 12, y + 6], fill=(178, 178, 178), width=1)
    d.line([x + 6, y, x + 6, y + 12], fill=(178, 178, 178), width=1)


def draw_card(d: ImageDraw.ImageDraw, x: int, y: int, w: int, card: dict) -> int:
    """Рисует карточку, возвращает её высоту."""
    pad = 12
    inner = w - 2 * pad
    lines = wrap(card["title"], F_CARD, inner)
    line_h = 21
    h = pad + len(lines) * line_h + 6 + 18 + 6 + 24 + pad

    d.rounded_rectangle([x, y, x + w, y + h], radius=9, fill=CARD, outline=BORDER, width=1)

    ty = y + pad
    for ln in lines:
        d.text((x + pad, ty), ln, font=F_CARD, fill=INK)
        ty += line_h

    # метаданные: иконка комментария + счётчик, справа — хеш коммита / номер PR
    my = ty + 3
    comment_icon(d, x + pad, my)
    d.text((x + pad + 20, my - 4), "1", font=F_META, fill=MUTED)
    if card.get("hash"):
        hash_text = card["hash"]
        hw = F_HASH.getlength(hash_text)
        d.text((x + w - pad - hw, my - 1), hash_text, font=F_HASH, fill=(163, 163, 163))

    # плашка срока
    py = my + 18
    label = card["date"]
    pw = F_META.getlength(label) + 32
    d.rounded_rectangle([x + pad, py, x + pad + pw, py + 24], radius=12,
                        outline=PILL_BORDER, width=1)
    calendar_icon(d, x + pad + 8, py + 4)
    d.text((x + pad + 22, py + 4), label, font=F_META, fill=(110, 110, 110))
    return h


COLUMNS = [
    ("Надо сделать", []),
    ("В работе", []),
    ("На проверке", [
        dict(title="Оформить отчёт по практической работе", date="19 дек.",
             hash=""),
    ]),
    ("Сделано", [
        dict(title="Зарегистрировать аккаунт GitHub", date="10 дек.",
             hash="@ulyanatubolceva28-code"),
        dict(title="Создать репозиторий проекта Space", date="17 дек.", hash=""),
        dict(title="Подготовить файлы разных форматов и загрузить в main",
             date="17 дек.", hash="a7a7072"),
        dict(title="Ветвь VtorayaVetv: схема ветвления и отчёт", date="19 дек.",
             hash="578e778"),
        dict(title="Ветвь TretyaVetv: текстовый файл о СКВ", date="19 дек.",
             hash="b5c6893"),
        dict(title="Слияние ветвей через pull request", date="19 дек.",
             hash="PR #1 · #2"),
        dict(title="Форк внешнего репозитория", date="19 дек.",
             hash="octocat/Hello-World"),
    ]),
]


def main() -> None:
    # высота полотна подбирается под самую заполненную колонку
    cards_h = max(
        sum(12 + len(wrap(c["title"], F_CARD, 300)) * 21 + 6 + 18 + 6 + 24 + 12 for c in cards)
        + 10 * max(len(cards) - 1, 0)
        for _, cards in COLUMNS
    )
    height = 112 + 62 + cards_h + 70
    img = Image.new("RGB", (W, height), BG)
    d = ImageDraw.Draw(img)

    # правая панель с иконками
    d.rounded_rectangle([W - 74, 12, W - 12, height - 12], radius=14, fill=PANEL)
    for i in range(8):
        cy = 78 + i * 92
        d.rounded_rectangle([W - 60, cy, W - 26, cy + 34], radius=8,
                            outline=(236, 234, 235), width=1)
        d.ellipse([W - 52, cy + 8, W - 34, cy + 26], outline=(196, 192, 196), width=1)

    # основная панель доски
    board_r = W - 92
    d.rounded_rectangle([12, 12, board_r, height - 12], radius=16, fill=PANEL)

    # заголовок доски: иконка-«косточка» и название
    for r in range(3):
        for c in range(2):
            d.ellipse([30 + c * 7, 34 + r * 8, 34 + c * 7, 38 + r * 8], fill=(150, 150, 150))
    d.text((52, 24), "Программная инженерия: практические работы", font=F_TITLE, fill=INK)
    d.text((53, 62), "Веб-приложение Space  ·  практическая работа № 5  ·  14–19 декабря 2026",
           font=F_SUB, fill=(150, 150, 150))

    top, bottom = 112, height - 28
    col_gap = 14
    left, right = 26, board_r - 16
    col_w = (right - left - 3 * col_gap) // 4

    for idx, (name, cards) in enumerate(COLUMNS):
        x0 = left + idx * (col_w + col_gap)
        x1 = x0 + col_w
        d.rounded_rectangle([x0, top, x1, bottom], radius=12, fill=COL_BG)
        if idx:
            d.line([x0 - col_gap // 2, top + 16, x0 - col_gap // 2, bottom - 16],
                   fill=(233, 231, 232), width=1)

        # заголовок колонки и счётчик
        d.text((x0 + 18, top + 18), name, font=F_HEAD, fill=INK)
        num = str(len(cards))
        bw = 30 if len(num) == 1 else 38
        d.rounded_rectangle([x1 - 18 - bw, top + 15, x1 - 18, top + 43], radius=7, fill=BADGE)
        nw = F_BADGE.getlength(num)
        d.text((x1 - 18 - bw / 2 - nw / 2, top + 21), num, font=F_BADGE, fill=(255, 255, 255))

        cy = top + 62
        for card in cards:
            ch = draw_card(d, x0 + 14, cy, col_w - 28, card)
            cy += ch + 12

        # «+ Добавить карточку»
        dashed_plus(d, x0 + 18, cy + 6)
        d.text((x0 + 38, cy + 2), "Добавить карточку", font=F_TINY, fill=(178, 178, 178))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT)
    print("OK", OUT, img.size)


if __name__ == "__main__":
    main()
