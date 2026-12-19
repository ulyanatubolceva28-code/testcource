#!/usr/bin/env python3
"""Конвертер отчётов по практическим работам из Markdown в DOCX.

Поддерживаемый синтаксис:
  ---            в начале файла — блок метаданных (ключ: значение) для титульного листа
  # текст        заголовок 1-го уровня
  ## текст       заголовок 2-го уровня
  ### текст      заголовок 3-го уровня
  обычный текст  абзац с красной строкой, выравнивание по ширине
  - пункт        маркированный список
  1. пункт       нумерованный список (нумерация вручную, чтобы списки не «склеивались»)
  | a | b |      таблица (первая строка — «шапка», вторая — разделитель |---|)
  !t Подпись     заголовок таблицы (ставится перед таблицей)
  !i файл|Ширина  изображение по центру (ширина в см, необязательно)
  ^ Подпись      подпись рисунка по центру
  > примечание   врезка (курсив, отступ)
  <pagebreak>    разрыв страницы
  <center>текст  абзац по центру без красной строки
  <code> ... </code>  блок моноширинного текста (листинг)
"""
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
BASE_SIZE = 14
TABLE_SIZE = 12
CAPTION_SIZE = 12
CODE_FONT = "Consolas"


# ---------------------------------------------------------------- утилиты
def set_run_font(run, name=FONT, size=BASE_SIZE, bold=False, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


INLINE_RE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+?`)")


def add_inline(par, text, size=BASE_SIZE, base_bold=False, base_italic=False, color=None):
    """Добавляет в абзац текст с поддержкой **жирного**, *курсива* и `кода`."""
    for chunk in INLINE_RE.split(text):
        if not chunk:
            continue
        bold, italic, mono = base_bold, base_italic, False
        if chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4:
            chunk, bold = chunk[2:-2], True
        elif chunk.startswith("*") and chunk.endswith("*") and len(chunk) > 2:
            chunk, italic = chunk[1:-1], True
        elif chunk.startswith("`") and chunk.endswith("`") and len(chunk) > 2:
            chunk, mono = chunk[1:-1], True
        run = par.add_run(chunk)
        if mono:
            set_run_font(run, CODE_FONT, size)
        else:
            set_run_font(run, FONT, size, bold, italic)
        if color:
            run.font.color.rgb = color


def para(doc, text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.25, size=BASE_SIZE,
         bold=False, italic=False, space_before=0, space_after=0, spacing=1.5,
         keep_with_next=False, color=None, left_indent=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(indent) if indent else None
    pf.left_indent = Cm(left_indent) if left_indent else None
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = spacing
    pf.keep_with_next = keep_with_next
    if text:
        add_inline(p, text, size=size, base_bold=bold, base_italic=italic, color=color)
    return p


def heading(doc, text, level=1):
    text = re.sub(r"^\s*#+\s*", "", text).strip()
    if level == 1:
        return para(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, bold=True,
                    space_before=12, space_after=12, keep_with_next=True)
    if level == 2:
        return para(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.25, bold=True,
                    space_before=10, space_after=6, keep_with_next=True)
    return para(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.25, bold=True,
                italic=True, space_before=8, space_after=4, keep_with_next=True)


def set_cell_borders(cell, sz=6):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:color"), "000000")
        borders.append(el)
    # w:tcBorders должен стоять после w:tcW и до w:shd
    tcPr.insert_element_before(borders, "w:shd", "w:noWrap", "w:tcMar",
                               "w:textDirection", "w:tcFitText", "w:vAlign",
                               "w:hideMark")


def shade_cell(cell, fill="EFEFEF"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tcPr.insert_element_before(shd, "w:noWrap", "w:tcMar", "w:textDirection",
                               "w:tcFitText", "w:vAlign", "w:hideMark")


DEFAULT_WIDTHS = {
    2: [5.2, 11.3],
    3: [4.6, 6.4, 5.5],
    4: [2.0, 4.4, 5.0, 5.1],
    5: [1.7, 3.3, 2.6, 4.4, 4.5],
}


def add_table(doc, rows, widths=None, header=True):
    rows = [[c.strip() for c in r] for r in rows]
    ncols = max(len(r) for r in rows)
    rows = [r + [""] * (ncols - len(r)) for r in rows]
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if not widths:
        widths = DEFAULT_WIDTHS.get(ncols)
        if widths:
            scale = 16.5 / sum(widths)
            widths = [w * scale for w in widths]
    if widths:
        # элемент w:tblLayout должен стоять до w:tblCellMar/w:tblLook
        tblPr = table._tbl.tblPr
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.insert_element_before(layout, "w:tblCellMar", "w:tblLook",
                                    "w:tblCaption", "w:tblDescription")
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = ""
            set_cell_borders(cell)
            lines = val.split("<br>") if val else [""]
            for k, line in enumerate(lines):
                p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
                pf = p.paragraph_format
                pf.space_before = Pt(2)
                pf.space_after = Pt(2)
                pf.line_spacing = 1.0
                pf.first_line_indent = None
                pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
                if header and i == 0:
                    add_inline(p, line, size=CAPTION_SIZE, base_bold=True)
                else:
                    add_inline(p, line, size=TABLE_SIZE)
            if header and i == 0:
                shade_cell(cell)
    if widths:
        for j, w in enumerate(widths[:ncols]):
            for row in table.rows:
                row.cells[j].width = Cm(w)
    # повторять шапку таблицы на новой странице
    if header and len(table.rows):
        trPr = table.rows[0]._tr.get_or_add_trPr()
        el = OxmlElement("w:tblHeader")
        el.set(qn("w:val"), "true")
        trPr.append(el)
    return table


def add_image(doc, path, width_cm=None):
    if not os.path.exists(path):
        para(doc, f"[не найден файл изображения: {path}]", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
        return
    if width_cm:
        width = Cm(width_cm)
    else:
        try:
            from PIL import Image
            with Image.open(path) as im:
                w_px, h_px = im.size
            max_w = 16.0
            width = Cm(min(max_w, w_px / 96.0 * 2.54))
            if width < Cm(6):
                width = Cm(6)
            if width > Cm(16):
                width = Cm(16)
        except Exception:
            width = Cm(14)
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=width)


# ---------------------------------------------------------------- титульный лист
def title_page(doc, meta):
    def line(text, **kw):
        kw.setdefault("indent", 0)
        kw.setdefault("align", WD_ALIGN_PARAGRAPH.CENTER)
        kw.setdefault("spacing", 1.0)
        return para(doc, text, **kw)

    line(meta.get("ministry", "МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ"),
         size=12)
    line(meta.get("university", "Санкт-Петербургский государственный электротехнический"),
         size=12)
    line(meta.get("university2", "университет «ЛЭТИ» им. В.И. Ульянова (Ленина)"), size=12)
    line(meta.get("faculty", "Факультет информационно-измерительных и биотехнических систем"),
         size=12, space_after=6)
    for _ in range(5):
        line("", size=12)
    line(meta.get("work_type", "ОТЧЁТ"), size=16, bold=True, space_after=6)
    label = meta.get("work_label") or f"по практической работе № {meta.get('work_no', '')}"
    line(label, size=14, space_after=6)
    title_text = meta.get("title", "")
    if "«" not in title_text:
        title_text = f"«{title_text}»"
    line(title_text, size=14, bold=True, space_after=6)
    if meta.get("discipline"):
        line(f"по дисциплине «{meta['discipline']}»", size=14)
    for _ in range(5):
        line("", size=12)
    # блок «выполнил / проверил» по правому краю
    right = [
        ("Выполнил(а):", meta.get("author", "____________________")),
        ("Группа:", meta.get("group", "____________________")),
        ("Проверила:", meta.get("teacher", "Турнецкая Е. Л.")),
    ]
    for label, value in right:
        p = para(doc, f"{label} {value}", align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, spacing=1.0)
        p.paragraph_format.left_indent = Cm(8.5)
    for _ in range(6):
        line("", size=12)
    line(meta.get("city", "Санкт-Петербург"), size=14, spacing=1.0)
    line(str(meta.get("year", "2026")) + " г.", size=14, spacing=1.0)
    doc.add_page_break()


# ---------------------------------------------------------------- разбор markdown
def parse_front_matter(text):
    meta = {}
    text = text.lstrip("\ufeff")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            block = text[3:end]
            for line in block.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            text = text[end + 4:]
    return meta, text


def split_table_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def convert(md_path, docx_path, base_dir=None):
    base_dir = base_dir or os.path.dirname(os.path.abspath(md_path))
    with open(md_path, encoding="utf-8") as fh:
        raw = fh.read()
    meta, body = parse_front_matter(raw)

    def subst(value):
        return re.sub(r"\{\{(\w+)\}\}",
                      lambda m: meta.get(m.group(1).lower(), "________"), value)

    # подстановка переменных вида {{author}} в тексте и в метаданных
    body = subst(body)
    meta = {k: subst(v) for k, v in meta.items()}

    doc = Document()
    # стили по умолчанию
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(BASE_SIZE)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)

    # нумерация страниц в нижнем колонтитуле по центру
    footer_p = sec.footer.paragraphs[0]
    footer_p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._element.addnext(fld)
    set_run_font(run, FONT, 12)

    if meta.get("titlepage", "yes").lower() not in ("no", "false", "0"):
        title_page(doc, meta)

    lines = body.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "<pagebreak>":
            doc.add_page_break()
            i += 1
            continue

        # блок кода
        if stripped.startswith("<code>"):
            i += 1
            buf = []
            while i < len(lines) and "</code>" not in lines[i]:
                buf.append(lines[i])
                i += 1
            i += 1
            for code_line in buf:
                p = doc.add_paragraph()
                pf = p.paragraph_format
                pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
                pf.first_line_indent = None
                pf.left_indent = Cm(0.5)
                pf.space_before = Pt(0)
                pf.space_after = Pt(0)
                pf.line_spacing = 1.0
                set_run_font(p.add_run(code_line if code_line else " "), CODE_FONT, 10)
            para(doc, "", indent=0, spacing=1.0)
            continue

        # таблица
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(
                r"^\|?[\s:-]*-[\s|:-]*$", lines[i + 1].strip()):
            rows = [split_table_row(stripped)]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_table_row(lines[i]))
                i += 1
            add_table(doc, rows)
            para(doc, "", indent=0, spacing=1.0, size=6)
            continue

        if stripped.startswith("!t "):
            para(doc, stripped[3:].strip(), align=WD_ALIGN_PARAGRAPH.LEFT, indent=0,
                 size=CAPTION_SIZE, space_before=6, space_after=2, spacing=1.0,
                 keep_with_next=True)
            i += 1
            continue

        if stripped.startswith("!i "):
            payload = stripped[3:].strip()
            if "|" in payload:
                fname, w = payload.split("|", 1)
                try:
                    width = float(w.strip().replace(",", "."))
                except ValueError:
                    width = None
            else:
                fname, width = payload, None
            add_image(doc, os.path.join(base_dir, fname.strip()), width)
            i += 1
            continue

        if stripped.startswith("^ "):
            para(doc, stripped[2:].strip(), align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
                 size=CAPTION_SIZE, space_before=0, space_after=8, spacing=1.0)
            i += 1
            continue

        if stripped.startswith("> "):
            para(doc, stripped[2:].strip(), align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0,
                 size=13, italic=True, left_indent=1.0, space_before=4, space_after=4,
                 spacing=1.0)
            i += 1
            continue

        if stripped.startswith("<center>"):
            para(doc, stripped[8:].strip(), align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
            i += 1
            continue

        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            heading(doc, stripped, min(level, 3))
            i += 1
            continue

        if stripped.startswith("- "):
            while i < len(lines) and lines[i].strip().startswith("- "):
                text = lines[i].strip()[2:]
                p = para(doc, "", indent=0)
                p.paragraph_format.left_indent = Cm(1.25)
                p.paragraph_format.first_line_indent = Cm(-0.5)
                add_inline(p, "– " + text)
                i += 1
            continue

        m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m and not stripped.startswith("**"):
            num = int(m.group(1))
            while i < len(lines):
                m2 = re.match(r"^\s*(\d+)\.\s+(.*)$", lines[i])
                if not m2:
                    break
                p = para(doc, "", indent=0)
                p.paragraph_format.left_indent = Cm(1.25)
                p.paragraph_format.first_line_indent = Cm(-1.25)
                add_inline(p, f"{num}. {m2.group(2)}")
                num += 1
                i += 1
            continue

        # обычный абзац: склеиваем соседние строки
        buf = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith(("#", "- ", "|", "!i ", "!t ", "^ ", "> ",
                                           "<pagebreak>", "<code>", "<center>"))
                    or re.match(r"^\d+\.\s", nxt)):
                break
            buf.append(nxt)
            i += 1
        para(doc, " ".join(buf))

    doc.save(docx_path)
    return docx_path


def main(argv):
    if len(argv) < 2:
        print("usage: md2docx.py <file.md|dir> [out.docx]")
        return 1
    target = argv[1]
    if os.path.isdir(target):
        paths = [os.path.join(target, f) for f in sorted(os.listdir(target))
                 if f.endswith(".md")]
    else:
        paths = [target]
    for md in paths:
        out = md[:-3] + ".docx"
        if len(argv) > 2 and not os.path.isdir(target):
            out = argv[2]
        convert(md, out)
        print(f"OK  {md} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
