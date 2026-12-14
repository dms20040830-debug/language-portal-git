"""Сборка пояснительной записки к проекту «Языковой портал» в DOCX."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "report"
REPORT.mkdir(parents=True, exist_ok=True)
OUT = REPORT / "Пояснительная_записка.docx"

INK = "172922"
GREEN = "1F5A4D"
CORAL = "BD603D"
MUTED = "5D6D66"
SAGE = "8DBFB0"
SAGE_LIGHT = "E7F2ED"
CORAL_LIGHT = "FBEDE6"
SUN_LIGHT = "FCF3D9"
CREAM = "FAF7F0"
WHITE = "FFFFFF"
BORDER = "D6E0DA"

BODY_FONT = "Segoe UI"
MONO_FONT = "Consolas"


def rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def set_run_font(run, name: str = BODY_FONT, size: float | None = None, bold: bool | None = None,
                 italic: bool | None = None, color: str | None = None) -> None:
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = rgb(color)


def add_bottom_border(paragraph, color: str = BORDER, size: int = 6) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    borders = p_pr.find(qn("w:pBdr"))
    if borders is None:
        borders = OxmlElement("w:pBdr")
        p_pr.append(borders)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top: int = 70, start: int = 90, bottom: int = 70, end: int = 90) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color: str = BORDER, size: int = 4) -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), str(size))
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)
        borders.append(element)
    tbl_pr.append(borders)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def set_row_cant_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    cant_split.set(qn("w:val"), "true")
    tr_pr.append(cant_split)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths_cm: list[float],
              font_size: float = 8.4, header_fill: str = GREEN, first_col_bold: bool = False):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    header_cells = table.rows[0].cells
    for index, (cell, value) in enumerate(zip(header_cells, headers)):
        cell.width = Cm(widths_cm[index])
        set_cell_shading(cell, header_fill)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        run = paragraph.add_run(value)
        set_run_font(run, size=font_size, bold=True, color=WHITE)
    set_repeat_table_header(table.rows[0])
    for row_index, values in enumerate(rows, start=1):
        row = table.add_row()
        set_row_cant_split(row)
        for col_index, (cell, value) in enumerate(zip(row.cells, values)):
            cell.width = Cm(widths_cm[col_index])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if row_index % 2 == 0:
                set_cell_shading(cell, "F6F9F7")
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(value)
            set_run_font(run, size=font_size, bold=(first_col_bold and col_index == 0))
    for index, width in enumerate(widths_cm):
        table.columns[index].width = Cm(width)
    # Небольшой отступ после таблицы
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.line_spacing = 0.5
    return table


def add_caption(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(10)
    run = paragraph.add_run(text)
    set_run_font(run, size=8, italic=True, color=MUTED)


def add_figure(doc: Document, image_path: Path, width_cm: float, caption: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    add_caption(doc, caption)


def add_body(doc: Document, text: str, bold_prefix: str | None = None):
    paragraph = doc.add_paragraph()
    if bold_prefix and text.startswith(bold_prefix):
        first = paragraph.add_run(bold_prefix)
        set_run_font(first, bold=True)
        rest = paragraph.add_run(text[len(bold_prefix):])
        set_run_font(rest)
    else:
        run = paragraph.add_run(text)
        set_run_font(run)
    return paragraph


def add_bullet(doc: Document, text: str):
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.line_spacing = 1.1
    run = paragraph.add_run(text)
    set_run_font(run, size=10.3)
    return paragraph


def add_heading(doc: Document, text: str, level: int = 1):
    paragraph = doc.add_paragraph(style=f"Heading {level}")
    run = paragraph.add_run(text)
    if level == 1:
        set_run_font(run, size=19, bold=True, color=INK)
        paragraph.paragraph_format.space_before = Pt(6)
        paragraph.paragraph_format.space_after = Pt(10)
        add_bottom_border(paragraph, CORAL, 8)
    elif level == 2:
        set_run_font(run, size=13, bold=True, color=GREEN)
        paragraph.paragraph_format.space_before = Pt(12)
        paragraph.paragraph_format.space_after = Pt(5)
    else:
        set_run_font(run, size=11, bold=True, color=INK)
        paragraph.paragraph_format.space_before = Pt(8)
        paragraph.paragraph_format.space_after = Pt(3)
    paragraph.paragraph_format.keep_with_next = True
    return paragraph


def add_code_block(doc: Document, lines: list[str]) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, "DCE6E0", 4)
    cell = table.rows[0].cells[0]
    cell.width = Cm(17)
    set_cell_shading(cell, "F4F8F6")
    set_cell_margins(cell, top=90, start=140, bottom=90, end=140)
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0
    for index, line in enumerate(lines):
        if index:
            paragraph.add_run().add_break()
        run = paragraph.add_run(line)
        set_run_font(run, name=MONO_FONT, size=8.2, color=INK)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 0.5


def add_page_field(paragraph) -> None:
    begin_run = paragraph.add_run()
    set_run_font(begin_run, size=8, color=MUTED)
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    begin_run._r.append(fld_char_begin)

    instr_run = paragraph.add_run()
    set_run_font(instr_run, size=8, color=MUTED)
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    instr_run._r.append(instr_text)

    separator_run = paragraph.add_run()
    set_run_font(separator_run, size=8, color=MUTED)
    separator = OxmlElement("w:fldChar")
    separator.set(qn("w:fldCharType"), "separate")
    separator_run._r.append(separator)

    placeholder_run = paragraph.add_run("1")
    set_run_font(placeholder_run, size=8, color=MUTED)

    end_run = paragraph.add_run()
    set_run_font(end_run, size=8, color=MUTED)
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    end_run._r.append(fld_char_end)


def setup_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.4)
    normal.font.color.rgb = rgb(INK)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.space_before = Pt(0)
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), BODY_FONT)

    for name in ("List Bullet", "List Number"):
        style = doc.styles[name]
        style.font.name = BODY_FONT
        style.font.size = Pt(10.3)
        style.paragraph_format.space_after = Pt(2)
        style.paragraph_format.line_spacing = 1.1


def setup_sections(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.9)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(0.9)
    section.different_first_page_header_footer = True

    header = section.header
    hp = header.paragraphs[0]
    hp.text = ""
    hp.paragraph_format.space_after = Pt(2)
    run = hp.add_run("Языковой портал · пояснительная записка к практическому заданию")
    set_run_font(run, size=8, color=MUTED)
    add_bottom_border(hp, "DDE6E1", 4)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    run = fp.add_run("Страница ")
    set_run_font(run, size=8, color=MUTED)
    add_page_field(fp)
    footer_run = fp.add_run(" · 2026")
    set_run_font(footer_run, size=8, color=MUTED)

    section.first_page_header.paragraphs[0].text = ""
    section.first_page_footer.paragraphs[0].text = ""


def add_landscape_section(doc: Document):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Cm(29.7)
    section.page_height = Cm(21)
    section.left_margin = Cm(1.5)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(1.2)
    section.bottom_margin = Cm(1.2)
    section.header_distance = Cm(0.55)
    section.footer_distance = Cm(0.55)
    section.different_first_page_header_footer = False
    section.header.is_linked_to_previous = True
    section.footer.is_linked_to_previous = True
    return section


def add_portrait_section(doc: Document):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.9)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(0.9)
    section.different_first_page_header_footer = False
    section.header.is_linked_to_previous = True
    section.footer.is_linked_to_previous = True
    return section


def build() -> None:
    doc = Document()
    doc.core_properties.title = "Языковой портал — пояснительная записка"
    doc.core_properties.subject = "Практическое задание: UML-диаграммы, прототипы, сайт и база данных"
    doc.core_properties.author = "Учебный проект"
    doc.core_properties.keywords = "UML, HTML, CSS, JavaScript, Node.js, SQLite, Языковой портал"

    setup_styles(doc)
    setup_sections(doc)

    # ------------------------------------------------------------------ Обложка
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.add_run().add_picture(str(REPORT / "cover-accent.png"), width=Cm(17))

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(60)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.add_run().add_picture(str(ROOT / "site" / "assets" / "img" / "logo-mark.png"), width=Cm(4.2))

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run("ШКОЛА ИНОСТРАННЫХ ЯЗЫКОВ")
    set_run_font(run, size=8.5, bold=True, color=GREEN)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run("Языковой портал")
    set_run_font(run, size=38, bold=True, color=INK)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run("Пояснительная записка к практическому заданию")
    set_run_font(run, size=15, color=MUTED)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(22)
    run = paragraph.add_run("Диаграммы  ·  Прототипы  ·  Сайт  ·  База данных")
    set_run_font(run, size=10.5, bold=True, color=CORAL)

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(2.2)
    paragraph.paragraph_format.right_indent = Cm(2.2)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(22)
    run = paragraph.add_run(
        "Проектирование и разработка сайта школы иностранных языков с онлайн-записью "
        "на бесплатный урок, клиентской и серверной валидацией и хранением заявок в SQLite."
    )
    set_run_font(run, size=10.5, color=INK)

    info = doc.add_table(rows=4, cols=2)
    info.alignment = WD_TABLE_ALIGNMENT.CENTER
    info.autofit = False
    set_table_borders(info, "E3EAE6", 4)
    info_rows = [
        ("Состав работы", "UML-диаграммы · прототипы · сайт · база данных"),
        ("Технологии", "HTML5, CSS3, JavaScript, Node.js, SQLite"),
        ("Среда", "Windows, Node.js 24.21, SQLite 3.53"),
        ("Дата", "14 декабря 2026 г."),
    ]
    for row_index, (label, value) in enumerate(info_rows):
        left, right = info.rows[row_index].cells
        left.width = Cm(4.4)
        right.width = Cm(11.4)
        set_cell_margins(left, top=70, start=100, bottom=70, end=100)
        set_cell_margins(right, top=70, start=100, bottom=70, end=100)
        left_p = left.paragraphs[0]
        right_p = right.paragraphs[0]
        for p in (left_p, right_p):
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
        lr = left_p.add_run(label)
        set_run_font(lr, size=8.8, bold=True, color=GREEN)
        rr = right_p.add_run(value)
        set_run_font(rr, size=8.8, color=INK)
    for col_index, width in enumerate((4.4, 11.4)):
        info.columns[col_index].width = Cm(width)

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(36)
    paragraph.paragraph_format.space_after = Pt(18)
    paragraph.paragraph_format.left_indent = Cm(4.5)
    for line in (
        "Выполнил(а): ______________________________________",
        "Группа: ___________________________________________",
        "Проверил(а): ______________________________________",
    ):
        run = paragraph.add_run(line)
        set_run_font(run, size=10, color=INK)
        paragraph.add_run().add_break()

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(12)
    run = paragraph.add_run("Учебный проект · 2026")
    set_run_font(run, size=8, color=MUTED)

    doc.add_page_break()

    # ---------------------------------------------------------------- Содержание
    add_heading(doc, "Содержание", 1)
    contents = [
        ("1. Исходные данные и предметная область", 3),
        ("2. Задание 1. Диаграммы прецедентов и классов", 3),
        ("3. Задание 2. Прототипы основных интерфейсов", 7),
        ("4. Задание 3. Сайт", 10),
        ("5. Задание 4. Онлайн-запись и база данных", 11),
        ("6. Тестирование", 14),
        ("7. Развёртывание, структура и версии", 15),
        ("8. Заключение", 15),
        ("Приложение А. Использованные изображения", 16),
        ("Приложение Б. Команды запуска", 16),
    ]
    for item, page_number in contents:
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(5)
        paragraph.paragraph_format.tab_stops.add_tab_stop(
            Cm(16.9), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        run = paragraph.add_run(item)
        set_run_font(run, size=10.5, color=INK)
        number_run = paragraph.add_run(f"\t{page_number}")
        set_run_font(number_run, size=10.5, color=INK)

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(18)
    paragraph.paragraph_format.left_indent = Cm(0.6)
    paragraph.paragraph_format.right_indent = Cm(0.6)
    run = paragraph.add_run(
        "Примечание. Скриншоты прототипов и диаграммы приведены в отчёте в уменьшенном виде; "
        "исходные PNG/SVG находятся в каталогах docs/diagrams и docs/prototypes."
    )
    set_run_font(run, size=8.5, italic=True, color=MUTED)
    doc.add_page_break()

    # ------------------------------------------------------------- Section 1
    add_heading(doc, "1. Исходные данные и предметная область", 1)
    add_body(
        doc,
        "Предметная область — школа иностранных языков «Языковой портал», которая проводит платные "
        "курсы английского, китайского, итальянского и испанского языков. Клиент выбирает курс, "
        "оставляет заявку с ФИО, телефоном и email, после чего менеджер уточняет детали по телефону. "
        "Клиент оплачивает обучение и передаёт менеджеру платёжный документ, менеджер записывает его "
        "на курс. По окончании обучения слушатель получает сертификат. Менеджер ведёт учёт слушателей "
        "и списков групп, а также рассылает слушателям уведомления о переносе или отмене занятий.",
    )
    add_body(
        doc,
        "В работе объединены четыре задачи: проектирование (UML-диаграммы прецедентов и классов), "
        "создание прототипов основных интерфейсов, разработка адаптивного сайта и реализация онлайн-записи "
        "с сохранением данных в базе. Исходные требования, тексты курсов, тарифная сетка и изображения "
        "предоставлены в файлах задания.",
    )
    add_heading(doc, "1.1. Краткое описание решения", 2)
    add_bullet(doc, "Сайт: главная страница, каталог курсов с калькулятором, страница записи, политика обработки данных и страница 404.")
    add_bullet(doc, "Технологии: HTML5, CSS3, JavaScript (ES-модули), Node.js (встроенные http и node:sqlite), SQLite. Внешних библиотек и CDN нет.")
    add_bullet(doc, "Данные: 4 курса, 3 тарифа и 12 цен; заявки сохраняются в таблицу applications и получают публичный номер.")
    add_bullet(doc, "Проверка: 29 автотестов; дополнительные браузерные проверки валидации, калькулятора, слайдера, меню и адаптивности.")
    add_heading(doc, "1.2. Соответствие исходным данным", 2)
    add_table(
        doc,
        ["Источник", "Что используется в проекте"],
        [
            ["Zachetnoe_zadanie.pdf", "Описание предметной области, требования к диаграммам, прототипам, сайту и записи"],
            ["kursy.txt", "Названия четырёх курсов, описания и цены «от»"],
            ["dannye_dlya_rascheta_stoimosti_kursa.txt", "Матрица цен 4 × 3, диапазон 8–15 занятий, пример расчёта 7 600 ₽"],
            ["13 изображений и логотип", "Оформление курсов, галереи, прототипов и отчёта"],
        ],
        [5.0, 12.0],
    )

    # ------------------------------------------------------------- Section 2
    add_heading(doc, "2. Задание 1. Диаграммы прецедентов и классов", 1)
    add_body(
        doc,
        "Диаграммы выполнены в нотации UML с учётом текста задания. Векторные исходники (SVG) "
        "позволяют редактировать подписи и компоновку, PNG-версии используются в отчёте.",
    )

    add_heading(doc, "2.1. Диаграмма прецедентов", 2)
    add_body(
        doc,
        "На диаграмме два актёра: «Клиент» и «Менеджер». Граница системы — школа «Языковой портал». "
        "Клиент связан с прецедентами выбора курса и тарифа, оформления заявки, указания контактных данных, "
        "оплаты, предоставления платёжного документа и получения сертификата. Менеджер уточняет детали "
        "по телефону, проверяет оплату, записывает слушателя на курс, ведёт учёт слушателей и списков "
        "групп и отправляет рассылку по email.",
    )
    add_body(
        doc,
        "Отношения include показывают обязательные вложенные действия: оформление заявки включает выбор "
        "курса и указание ФИО, телефона и email; запись слушателя на курс включает проверку оплаты и документа. "
        "Это позволяет не дублировать общие шаги и точно отразить порядок, заданный в описании.",
    )

    add_heading(doc, "2.2. Диаграмма классов", 2)
    add_body(
        doc,
        "Диаграмма классов содержит 12 классов. Участники: «Клиент», «Слушатель» и «Менеджер». "
        "Заявка и платёж отражают взаимодействие клиента и менеджера. Учебный блок включает курс, "
        "тариф, ассоциативный класс «ЦенаТарифа», группу, запись на курс и сертификат. Отдельный класс "
        "«Уведомление» описывает рассылку о переносе или отмене занятий.",
    )
    add_body(
        doc,
        "Наследование «Клиент ← Слушатель» показывает, что слушатель сохраняет контактные данные клиента. "
        "Клиент создаёт заявки и оплачивает обучение; менеджер обрабатывает заявки, проверяет платежи, "
        "курирует группы и создаёт уведомления. Группа объединяет записи на курс; запись связывает "
        "слушателя, курс, тариф и (при наличии) группу. Сертификат выдаётся слушателю по курсу. "
        "Класс «ЦенаТарифа» хранит цену за занятие для конкретной пары «курс × тариф».",
    )
    add_table(
        doc,
        ["Фрагмент описания из задания", "Элементы диаграмм"],
        [
            ["Клиент выбирает курс и записывается, указав ФИО, телефон, email и выбор курса", "Актёр «Клиент», прецеденты «Выбрать курс и тариф», «Оформить заявку…», «Указать ФИО…»; классы «Клиент», «Заявка», «Курс»"],
            ["Менеджер уточняет детали, созвонившись с клиентом", "Актёр «Менеджер», прецедент «Уточнить детали по телефону»"],
            ["Клиент оплачивает и предоставляет платёжный документ", "Прецеденты «Оплатить обучение», «Предоставить платёжный документ»; класс «Платёж» с атрибутом «номерДокумента»"],
            ["Менеджер записывает слушателя на курс", "Прецедент «Записать слушателя на курс»; классы «Слушатель», «ЗаписьНаКурс», «Группа»"],
            ["После окончания слушатель получает сертификат", "Прецедент «Получить сертификат»; класс «Сертификат»"],
            ["Менеджер ведёт учёт и рассылает уведомления по email", "Прецеденты «Вести учёт слушателей», «Вести списки групп», «Отправить рассылку…»; классы «Менеджер», «Группа», «Уведомление»"],
        ],
        [7.1, 9.9],
    )
    add_body(
        doc,
        "Диаграммы приведены на следующих двух страницах в альбомной ориентации. Рисунок 2.1 — "
        "диаграмма вариантов использования, рисунок 2.2 — диаграмма классов.",
    )

    # ------------------------------------------------- Диаграммы (landscape)
    add_landscape_section(doc)
    add_figure(doc, ROOT / "docs" / "diagrams" / "use-case.png", 25.3, "Рисунок 2.1 — Диаграмма прецедентов школы «Языковой портал»")

    add_landscape_section(doc)
    add_figure(doc, ROOT / "docs" / "diagrams" / "class-diagram.png", 24.8, "Рисунок 2.2 — Диаграмма классов")

    # Возврат в портретную ориентацию
    add_portrait_section(doc)

    # ------------------------------------------------------------- Section 3
    add_heading(doc, "3. Задание 2. Прототипы основных интерфейсов", 1)
    add_body(
        doc,
        "Прототипы выполнены как высокодетализированные макеты (high-fidelity) и совпадают с реализованным "
        "сайтом. Для каждого интерфейса подготовлены десктопная и мобильная версии. Полноэкранные файлы "
        "находятся в каталоге docs/prototypes, промежуточные состояния — в docs/screenshots.",
    )
    add_heading(doc, "3.1. Визуальная концепция", 2)
    add_bullet(doc, "Палитра: тёплый молочный фон, глубокий зелёный для текста и кнопок, шалфейный и коралловый для акцентов, жёлтый для иллюстраций.")
    add_bullet(doc, "Типографика: крупные заголовки без засечек, акцентные слова — курсивный шрифт с засечками. Это поддерживает энергичный, но взрослый тон школы.")
    add_bullet(doc, "Компоненты: скруглённые карточки с тонкой обводкой, pill-кнопки, нумерованные шаги, цветовые метки языков и мягкие тени.")
    add_bullet(doc, "Контент: главный акцент на разговорной практике и прозрачных условиях; цены и тарифы вынесены в калькулятор.")

    add_heading(doc, "3.2. Главная страница", 2)
    add_body(
        doc,
        "Первый экран содержит девиз «Говорите свободно — понимайте мир» и кнопку «Записаться на "
        "бесплатный урок». Ниже расположены три карточки преимуществ с формулировками из задания, "
        "фотоблок атмосферы, четыре карточки курсов, слайдер отзывов и контакты в подвале. Слайдер "
        "отзывов поддерживает стрелки, точки, клавиши и автопрокрутку с паузой.",
    )
    add_figure(doc, ROOT / "docs" / "screenshots" / "home-hero.png", 15.0, "Рисунок 3.1 — Главная страница: первый экран")
    add_figure(doc, ROOT / "docs" / "screenshots" / "home-reviews.png", 12.8, "Рисунок 3.2 — Слайдер отзывов с элементами управления")

    add_heading(doc, "3.3. Страница курсов и калькулятор", 2)
    add_body(
        doc,
        "Курсы представлены крупными чередующимися карточками: название, изображение, краткая характеристика, "
        "факты о формате, цена «от» и действия. Каталог целиком и все четыре карточки приведены в прототипе "
        "02-courses-desktop.png. Калькулятор выбирает язык, тариф, продолжительность занятия и количество "
        "занятий в месяц; итог обновляется без перезагрузки. Под калькулятором приведён пример из задания — "
        "7 600 ₽ для китайского языка на тарифе «Комфортный».",
    )
    add_figure(doc, ROOT / "docs" / "screenshots" / "calculator-example.png", 13.4, "Рисунок 3.3 — Калькулятор: пример из задания, 7 600 ₽")

    add_heading(doc, "3.4. Страница записи", 2)
    add_body(
        doc,
        "Форма содержит пять обязательных элементов: ФИО, телефон, email, выбор курса и согласие на обработку "
        "персональных данных. Ошибки выводятся одновременно в общем блоке и рядом с конкретным полем; после "
        "успешного сохранения форма заменяется подтверждением с номером заявки. Рядом размещены шаги после "
        "заявки и контактный блок.",
    )
    add_figure(doc, ROOT / "docs" / "screenshots" / "booking-form.png", 12.4, "Рисунок 3.4 — Страница записи на бесплатный урок")

    add_heading(doc, "3.5. Адаптивность", 2)
    add_body(
        doc,
        "На ширине до 1020 px навигация сворачивается в кнопку-меню, сетки переходят в одну-две колонки, "
        "изображения сохраняют пропорции. На 320–390 px формы, калькулятор и карточки не создают "
        "горизонтальной прокрутки; проверка выполнена автоматически для ширин 320, 360, 390, 768, 1024 и 1440 px.",
    )
    add_figure(doc, ROOT / "docs" / "screenshots" / "mobile-triptych.png", 12.0, "Рисунок 3.5 — Мобильные версии главной, курсов и записи")

    # ------------------------------------------------------------- Section 4
    add_heading(doc, "4. Задание 3. Сайт", 1)
    add_heading(doc, "4.1. Структура и навигация", 2)
    add_body(
        doc,
        "Сайт состоит из пяти HTML-страниц. Общие шапка и подвал дублируются на всех страницах; активный "
        "раздел выделен в навигации. Переход на страницу «Курсы» доступен из шапки, главного экрана, "
        "карточек курсов и подвала.",
    )
    add_table(
        doc,
        ["Страница", "Адрес", "Назначение"],
        [
            ["Главная", "/", "Девиз, запись на бесплатный урок, преимущества, отзывы, ссылки на курсы, контакты"],
            ["Курсы", "/courses.html", "Каталог курсов, цены, калькулятор, тарифы, FAQ"],
            ["Запись", "/booking.html", "Форма записи на бесплатный урок и сохранение заявки"],
            ["Политика", "/privacy.html", "Информация об обработке персональных данных"],
            ["404", "/404.html", "Сообщение для несуществующих адресов"],
        ],
        [2.6, 3.2, 11.2],
    )

    add_heading(doc, "4.2. Выполнение требований к интерфейсам", 2)
    add_table(
        doc,
        ["Требование", "Реализация"],
        [
            ["Девиз школы и кнопка «Записаться на бесплатный урок»", "Первый экран главной: eyebrow «Девиз школы», заголовок и основная CTA; кнопка также есть в шапке, финальном блоке и подвале"],
            ["Преимущества компании", "Три карточки с формулировками из задания: преподаватели, график и формат, отсутствие скрытых платежей"],
            ["Слайдер с отзывами", "Четыре отзыва, стрелки, точки, счётчик, автопрокрутка с кнопкой паузы и управлением с клавиатуры"],
            ["Контакты в подвале", "Адрес, телефон и email на всех страницах; кликабельные tel: и mailto:"],
            ["Переход на страницу «Курсы»", "Пункт навигации, кнопка «Выбрать курс», ссылки в карточках и подвале"],
            ["Актуальные курсы: название, стоимость, описание, изображение", "Четыре карточки с изображениями, описаниями, ценой «от» и тарифами"],
            ["Калькулятор: длительность, число занятий, тариф", "Четыре шага расчёта, пересчёт без перезагрузки, диапазон 8–15 занятий и три тарифа"],
            ["Страница записи: ФИО, телефон, email, курс, согласие", "Форма с маской телефона, проверкой формата и обязательным чекбоксом согласия"],
            ["Современный, энергичный, удобный дизайн", "Крупная типографика, цветовые акценты, анимации появления, адаптивные сетки, понятные состояния"],
        ],
        [6.0, 11.0],
    )

    add_heading(doc, "4.3. Технологии и архитектура", 2)
    add_body(
        doc,
        "Клиентская часть — статические HTML/CSS/JavaScript-файлы. JavaScript разделён на модули: "
        "catalog.js (справочник), pricing.js (формулы), calculator.js (интерфейс калькулятора), "
        "validation.js (общие правила), booking.js (поведение формы), main.js (меню, анимации, слайдер). "
        "Сервер на Node.js отдаёт статику и предоставляет JSON API; данные хранятся в SQLite.",
    )
    add_body(
        doc,
        "Серверная часть не использует внешние npm-пакеты: HTTP-сервер построен на node:http, база — на "
        "встроенном node:sqlite. Это упрощает запуск и исключает зависимость от сети. Схема создаётся при "
        "первом старте, а справочники заполняются из seed.sql.",
    )

    add_heading(doc, "4.4. Анимация, доступность и адаптивность", 2)
    add_bullet(doc, "Анимация: появление секций при прокрутке (IntersectionObserver), вход первого экрана, «плавающие» языковые метки, hover-эффекты карточек, плавная смена слайдов и подсветка изменения цены.")
    add_bullet(doc, "Доступность: семантические ориентиры, ссылка «Перейти к содержанию», подписи полей, aria-атрибуты ошибок и слайдера, видимый фокус, управление слайдером стрелками клавиатуры.")
    add_bullet(doc, "Reduced motion: при системной настройке уменьшения движения анимации отключаются, слайдер не запускает автопрокрутку.")
    add_bullet(doc, "Адаптивность: контрольные точки 1180, 1100, 1020, 760 и 560 px; отдельная проработка мобильного меню и одноколоночных форм.")

    # ------------------------------------------------------------- Section 5
    add_heading(doc, "5. Задание 4. Онлайн-запись и база данных", 1)
    add_heading(doc, "5.1. Модель данных", 2)
    add_body(
        doc,
        "База данных SQLite содержит 15 таблиц. Справочники (курсы, тарифы, цены, преподаватели, менеджеры) "
        "заполняются из seed.sql; клиенты, заявки, студенты, платежи, записи, сертификаты и уведомления "
        "создаются в процессе работы. Схема находится в database/schema.sql.",
    )
    add_table(
        doc,
        ["Таблица", "Назначение"],
        [
            ["courses", "Курсы: название, описание, изображение, цена «от»"],
            ["tariffs", "Тарифы: выгодный, комфортный, усиленный"],
            ["tariff_prices", "Цены за 60 минут для пар «курс × тариф»"],
            ["managers", "Менеджеры школы"],
            ["teachers", "Преподаватели и их специализация"],
            ["study_groups", "Учебные группы и индивидуальные потоки"],
            ["clients", "Клиенты и их контактные данные"],
            ["applications", "Заявки на бесплатный урок"],
            ["students", "Слушатели, связанные с клиентами"],
            ["payments", "Платежи и платёжные документы"],
            ["enrollments", "Записи слушателей на курс и в группу"],
            ["certificates", "Выданные сертификаты"],
            ["notifications", "Уведомления о переносе или отмене занятий"],
            ["notification_recipients", "Получатели и статус доставки рассылки"],
            ["reviews", "Отзывы для слайдера"],
        ],
        [4.3, 12.7],
        font_size=8.0,
    )
    add_body(
        doc,
        "Целостность поддерживается внешними ключами, уникальными значениями (slug, коды тарифов, публичный "
        "номер заявки, номера сертификатов) и CHECK-ограничениями. В частности, группа должна содержать "
        "6–8 человек, индивидуальный формат — ровно одного слушателя, телефон заявки должен соответствовать "
        "маске +7(XXX)-XXX-XX-XX, а согласие на обработку данных обязательно.",
    )

    add_heading(doc, "5.2. Сервер и API", 2)
    add_body(
        doc,
        "После проверки на клиенте данные отправляются методом POST на /api/applications в формате JSON. "
        "Сервер повторно валидирует поля, проверяет существование курса, сохраняет заявку в транзакции и "
        "возвращает публичный номер. Прямого чтения заявок через API нет, чтобы не раскрывать персональные "
        "данные; для работы менеджера предполагается отдельный защищённый интерфейс.",
    )
    add_code_block(
        doc,
        [
            "POST /api/applications",
            "{",
            '  "fullName": "Иванова Анна Сергеевна",',
            '  "phone": "+7(999)-123-45-67",',
            '  "email": "anna@example.ru",',
            '  "course": "chinese",',
            '  "consent": true',
            "}",
            "",
            "201 Created",
            '{ "ok": true, "application": { "publicId": "LP-2026-000001",',
            '  "createdAt": "2026-12-14T11:42:59.848Z" } }',
        ],
    )
    add_table(
        doc,
        ["Метод", "Маршрут", "Результат"],
        [
            ["GET", "/api/health", "Состояние сервиса"],
            ["GET", "/api/catalog", "Курсы, тарифы и цены из БД"],
            ["POST", "/api/applications", "201 — заявка сохранена; 422 — ошибки полей; 400/413/415 — ошибки запроса"],
        ],
        [1.6, 4.2, 11.2],
    )

    add_heading(doc, "5.3. Валидация полей", 2)
    add_table(
        doc,
        ["Поле", "Правило", "Где проверяется"],
        [
            ["ФИО", "Только кириллица и пробелы; минимум два слова, в каждом не менее двух букв; до 120 символов", "Клиент и сервер"],
            ["Телефон", "Формат +7(XXX)-XXX-XX-XX; маска при вводе; поддержка вставки номера", "Клиент и сервер"],
            ["Email", "Формат name@example.ru, до 254 символов; адрес приводится к нижнему регистру", "Клиент и сервер"],
            ["Курс", "Одно из значений: english, chinese, italian, spanish", "Клиент и сервер; курс дополнительно проверяется по БД"],
            ["Согласие", "Обязательный чекбокс; в БД сохраняется consent = 1", "Клиент, сервер и CHECK-ограничение БД"],
        ],
        [2.4, 11.2, 3.4],
    )
    add_body(
        doc,
        "Ошибки отображаются на форме: общий блок сообщает о наличии проблем, а под каждым полем выводится "
        "конкретная причина. Фокус автоматически переходит к первому невалидному полю. Если сервер вернул "
        "422, ошибки также переносятся в соответствующие поля.",
    )

    add_heading(doc, "5.4. Проверка сценария сохранения", 2)
    add_body(
        doc,
        "На рисунках 5.1 и 5.2 показаны состояния формы: ошибки для латиницы в ФИО, неполного телефона, "
        "некорректного email и отсутствующего согласия; затем успешная отправка с номером заявки. "
        "После успешного POST запись появляется в таблице applications, а форма заменяется подтверждением.",
    )
    add_figure(doc, ROOT / "docs" / "screenshots" / "booking-validation-errors.png", 15.4, "Рисунок 5.1 — Ошибки валидации на форме")
    add_figure(doc, ROOT / "docs" / "screenshots" / "booking-success.png", 15.4, "Рисунок 5.2 — Успешная заявка с публичным номером")

    add_heading(doc, "5.5. Безопасность и ограничения", 2)
    add_bullet(doc, "SQL-запросы выполняются через подготовленные выражения; пользовательский ввод не попадает в SQL-код.")
    add_bullet(doc, "Тело запроса ограничено 20 КБ; проверяются метод и Content-Type; сервер возвращает 400, 413, 415 и 422 для некорректных запросов.")
    add_bullet(doc, "CSP запрещает сторонние скрипты и фреймы, включены X-Content-Type-Options, X-Frame-Options и Referrer-Policy.")
    add_bullet(doc, "Административная панель, аутентификация и файловое хранилище платёжных документов не реализованы: они выходят за рамки перечисленных интерфейсов. Для них предусмотрены таблицы и ограничения.")

    # ------------------------------------------------------------- Section 6
    add_heading(doc, "6. Тестирование", 1)
    add_heading(doc, "6.1. Автотесты", 2)
    add_body(
        doc,
        "Тесты написаны на встроенном node:test и не требуют установки пакетов. Группы тестов и результаты:",
    )
    add_table(
        doc,
        ["Группа", "Тестов", "Проверяемый результат"],
        [
            ["Валидация", "10", "ФИО, телефон, email, курс, согласие, нормализация и ошибки"],
            ["Тарифный калькулятор", "7", "Матрица цен, пример 7 600 ₽, диапазон 8–15, 45/60/90 минут"],
            ["База данных", "4", "Создание схемы и seed, сохранение заявки, внешние ключи и CHECK-ограничения"],
            ["API и статика", "8", "health, catalog, POST 201/422/400/413/415, 404, 405, заголовки безопасности"],
        ],
        [4.2, 1.6, 11.2],
    )
    add_body(
        doc,
        "Итог: 29 из 29 тестов пройдено. Транскрипт запуска сохранён в docs/test-results.txt. "
        "Команда для повторного запуска:",
    )
    add_code_block(
        doc,
        [
            "node --test tests/validation.test.mjs tests/pricing.test.mjs \\",
            "  tests/database.test.mjs tests/api.test.mjs",
        ],
    )

    add_heading(doc, "6.2. Проверки в браузере", 2)
    add_table(
        doc,
        ["Проверка", "Результат"],
        [
            ["Невалидная форма", "Показаны 4 ошибки, фокус на первом невалидном поле, заявка не ушла"],
            ["Валидная форма", "Телефон отформатирован, заявка сохранена, показан номер LP-2026-…"],
            ["Калькулятор", "Китайский + «Комфортный» + 10 × 60 мин = 7 600 ₽; пересчёт 45/90 минут и 8–15 занятий"],
            ["Слайдер", "Переключение стрелками и точками, корректные aria-hidden и счётчик, пауза/запуск"],
            ["Мобильное меню", "Открытие/закрытие, aria-expanded, подпись кнопки"],
            ["Горизонтальная прокрутка", "0 px на всех проверенных страницах при 320, 360, 390, 768, 1024, 1440 px"],
        ],
        [5.0, 12.0],
    )
    add_body(
        doc,
        "Проверки выполнены в headless Microsoft Edge; для визуальной проверки использовались полноэкранные "
        "снимки, представленные в разделах 3 и 5.",
    )

    # ------------------------------------------------------------- Section 7
    add_heading(doc, "7. Развёртывание, структура и версии", 1)
    add_heading(doc, "7.1. Запуск", 2)
    add_code_block(
        doc,
        [
            "cd language-portal",
            "node server/server.mjs",
            "# затем открыть http://127.0.0.1:3000",
            "",
            "# сброс базы и повторное заполнение справочников",
            "node scripts/init-db.mjs --reset",
        ],
    )
    add_body(
        doc,
        "Требуется Node.js 22.13 или новее. Проект проверен на Node.js 24.21.0 и SQLite 3.53.4. "
        "Порт задаётся переменной PORT, адрес — HOST. База автоматически создаётся в data/language-portal.sqlite.",
    )
    add_heading(doc, "7.2. Структура проекта", 2)
    add_code_block(
        doc,
        [
            "site/          HTML, CSS, JS и изображения сайта",
            "server/        HTTP-сервер, статика, API, работа с SQLite",
            "database/      schema.sql и seed.sql",
            "data/          рабочая база (создаётся автоматически)",
            "tests/         автотесты node:test",
            "docs/          диаграммы, прототипы, скриншоты, отчёт, результаты тестов",
            "tools/         генерация диаграмм, обработка изображений, проверка ссылок",
        ],
    )
    add_heading(doc, "7.3. Версии и контроль версий", 2)
    add_body(
        doc,
        "Исходники подготовлены в локальном Git-репозитории: диаграммы, прототипы, сайт, тесты и "
        "документация зафиксированы коммитами. Удалённый репозиторий не подключён, поскольку в задании "
        "не указаны платформа, адрес и учётные данные; после выбора платформы достаточно добавить remote "
        "и выполнить push.",
    )
    add_heading(doc, "7.4. Ограничения", 2)
    add_bullet(doc, "Не реализована защищённая панель менеджера; учёт слушателей, платежей и групп предусмотрен на уровне БД.")
    add_bullet(doc, "Оплата и получение сертификата описаны в модели и диаграммах, но не подключены к платёжному шлюзу или генератору PDF.")
    add_bullet(doc, "Контакты, отзывы, расписание и имя менеджера — демонстрационные.")
    add_bullet(doc, "Перед публикацией изображений из задания необходимо проверить их лицензии.")

    # ------------------------------------------------------------- Section 8
    add_heading(doc, "8. Заключение", 1)
    add_body(
        doc,
        "В результате работы над проектом создано целостное веб-решение для школы иностранных языков. "
        "Построены диаграммы прецедентов и классов, отражающие путь клиента от выбора курса до получения "
        "сертификата и задачи менеджера. Разработаны прототипы и реализованы адаптивные страницы с "
        "фирменным визуальным языком, анимацией и понятной навигацией.",
    )
    add_body(
        doc,
        "Форма записи проверяет все поля на клиенте и сервере, сохраняет заявку в SQLite и возвращает "
        "публичный номер. Калькулятор воспроизводит тарифную сетку из задания, включая контрольный пример "
        "7 600 ₽. Автотесты и браузерные проверки подтверждают работоспособность основных сценариев и "
        "отсутствие горизонтальной прокрутки на ключевых разрешениях.",
    )
    add_body(
        doc,
        "Проект можно развивать в сторону личного кабинета слушателя, защищённой панели менеджера, "
        "онлайн-оплаты и автоматической выдачи сертификатов. Заложенная модель данных уже содержит для "
        "этого необходимые сущности.",
    )

    # ------------------------------------------------------------- Приложение А
    add_heading(doc, "Приложение А. Использованные изображения", 1)
    add_body(
        doc,
        "Изображения из задания обработаны для веба: уменьшены до разумных размеров, переведены в JPEG/WebP, "
        "для логотипа и клипарта ABC удалён фон. Ниже — соответствие исходных файлов и результатов.",
    )
    add_table(
        doc,
        ["Исходный файл", "Результат в проекте"],
        [
            ["preview_image20210302-28802-ynigrm.png", "logo-mark.png, logo-original.png"],
            ["png-clipart-world-language-…-foreign-language.png", "abc.png, abc.webp"],
            ["hitrosti-kotorye-pomogut-vyuchit-anglijskij-yazyk.jpg", "hero-english.jpg"],
            ["istockphoto-1047570732-612x612.jpg", "english-illustration.jpg"],
            ["20-luchshih-kursov-kitajskogo-yazyka-v-moskve-1232.jpg", "chinese-chalkboard.jpg"],
            ["istockphoto-157481419-612x612.jpg", "chinese-classroom.jpg"],
            ["Montazhnaya-oblast-3.png", "italian-woman.jpg"],
            ["Group_256.jpg", "italian-tablet.jpg"],
            ["kursy-italianskogo-dlya-borodatyh.jpg", "italian-man.jpg"],
            ["istockphoto-1055903384-612x612.jpg", "spanish-illustration.jpg"],
            ["isp.jpg", "spanish-woman.jpg"],
            ["0TBzo8PI3tXRcgS8.jpg", "spanish-chalkboard.jpg"],
            ["glory05-300x200.jpg", "english-flags.jpg"],
            ["istockphoto-1089685650-1024x1024.jpg", "language-books.jpg"],
        ],
        [8.8, 8.2],
        font_size=7.8,
    )

    # ------------------------------------------------------------- Приложение Б
    add_heading(doc, "Приложение Б. Команды запуска", 1)
    add_code_block(
        doc,
        [
            "node server/server.mjs                 # запуск сайта",
            "node scripts/init-db.mjs --reset      # пересоздать SQLite-базу",
            "node --test tests/validation.test.mjs tests/pricing.test.mjs \\",
            "  tests/database.test.mjs tests/api.test.mjs   # автотесты",
            "python tools/check_links.py            # проверка ссылок и изображений",
            "python tools/make_diagrams.py          # пересобрать SVG-диаграммы",
            "python tools/build_report.py           # пересобрать этот отчёт",
        ],
    )

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
