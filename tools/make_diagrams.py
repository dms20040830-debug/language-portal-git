"""Генерация векторных диаграмм проекта «Языковой портал».

Скрипт создаёт:
  docs/diagrams/use-case.svg — диаграмма вариантов использования;
  docs/diagrams/class-diagram.svg — диаграмма классов;

PNG-версии получаются рендерингом SVG в headless-браузере.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#172922"
MUTED = "#5D6D66"
GREEN = "#1F5A4D"
SAGE = "#8DBFB0"
SAGE_L = "#E7F2ED"
CORAL = "#EF9F7B"
CORAL_L = "#FBEDE6"
SUN = "#F1C861"
SUN_L = "#FCF3D9"
PAPER = "#FFFDF8"
LINE = "#BFCBC4"
DASH = "#7D9289"
FONT = "Segoe UI, Arial, sans-serif"
SERIF = "Georgia, Times New Roman, serif"


def esc(value: object) -> str:
    return escape(str(value), quote=True)


def text(
    x: float,
    y: float,
    value: str,
    size: float = 16,
    weight: int = 600,
    fill: str = INK,
    anchor: str = "start",
    family: str = FONT,
    italic: bool = False,
    halo: bool = False,
    opacity: float = 1,
) -> str:
    attrs = [
        f'x="{x:.1f}"',
        f'y="{y:.1f}"',
        f'font-family="{family}"',
        f'font-size="{size}"',
        f'font-weight="{weight}"',
        f'fill="{fill}"',
        f'text-anchor="{anchor}"',
    ]
    if italic:
        attrs.append('font-style="italic"')
    if opacity != 1:
        attrs.append(f'opacity="{opacity}"')
    if halo:
        attrs.append('paint-order="stroke" stroke="#FFFDF8" stroke-width="7" stroke-linejoin="round"')
    return f"<text {' '.join(attrs)}>{esc(value)}</text>"


def lines_block(
    x: float,
    y: float,
    rows: list[str],
    size: float = 15.5,
    step: float = 22,
    fill: str = INK,
    weight: int = 500,
    family: str = FONT,
) -> str:
    out = []
    for i, row in enumerate(rows):
        out.append(text(x, y + i * step, row, size=size, fill=fill, weight=weight, family=family))
    return "".join(out)


def svg_start(width: int, height: int, title: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">
<rect width="{width}" height="{height}" fill="{PAPER}"/>
"""


def header(width: int, eyebrow: str, title: str, subtitle: str) -> str:
    return f"""
<rect x="0" y="0" width="{width}" height="8" fill="{CORAL}"/>
<rect x="0" y="8" width="{width}" height="4" fill="{SAGE}"/>
{text(58, 47, eyebrow, size=14, weight=700, fill=GREEN)}
{text(58, 87, title, size=34, weight=700, fill=INK)}
{text(58, 115, subtitle, size=16, weight=400, fill=MUTED)}
"""


def footer(width: int, height: int, note: str) -> str:
    return f"""
<line x1="58" y1="{height - 38}" x2="{width - 58}" y2="{height - 38}" stroke="{LINE}" stroke-width="1"/>
{text(58, height - 14, note, size=13, weight=400, fill=MUTED)}
{text(width - 58, height - 14, 'Языковой портал · UML', size=13, weight=600, fill=GREEN, anchor='end')}
"""


# ---------------------------------------------------------------------------
# Диаграмма прецедентов
# ---------------------------------------------------------------------------

def actor(cx: float, cy: float, label: str, sublabel: str) -> str:
    """Простая фигура актёра: голова, корпус, руки, ноги."""
    return f"""
<g>
  <circle cx="{cx}" cy="{cy}" r="23" fill="{PAPER}" stroke="{INK}" stroke-width="2.4"/>
  <line x1="{cx}" y1="{cy + 23}" x2="{cx}" y2="{cy + 101}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>
  <line x1="{cx - 39}" y1="{cy + 54}" x2="{cx + 39}" y2="{cy + 54}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>
  <line x1="{cx}" y1="{cy + 101}" x2="{cx - 31}" y2="{cy + 155}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>
  <line x1="{cx}" y1="{cy + 101}" x2="{cx + 31}" y2="{cy + 155}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>
  {text(cx, cy + 186, label, size=22, weight=700, fill=INK, anchor='middle')}
  {text(cx, cy + 212, sublabel, size=14, weight=400, fill=MUTED, anchor='middle')}
</g>
"""


def use_case(cx: float, cy: float, rx: float, ry: float, label: list[str] | str, fill: str, stroke: str) -> str:
    rows = [label] if isinstance(label, str) else label
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>']
    if len(rows) == 1:
        out.append(text(cx, cy + 6, rows[0], size=15.2, weight=600, fill=INK, anchor="middle"))
    else:
        start = cy - (len(rows) - 1) * 9
        for i, row in enumerate(rows):
            out.append(text(cx, start + i * 19 + 5, row, size=14.8, weight=600, fill=INK, anchor="middle"))
    return "".join(out)


def make_use_case() -> None:
    width, height = 1860, 1180
    parts = [svg_start(width, height, "Диаграмма вариантов использования школы «Языковой портал»")]
    parts.append(header(width, "ЗАДАНИЕ 1 · UML · ВАРИАНТЫ ИСПОЛЬЗОВАНИЯ", "Диаграмма прецедентов",
                        "Школа иностранных языков «Языковой портал»: запись, оплата, обучение и сопровождение слушателей"))

    # системная граница
    bx, by, bw, bh = 430, 165, 1010, 860
    parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="28" fill="#FFFDF8" stroke="{INK}" stroke-width="2.2"/>')
    parts.append(text(bx + bw / 2, by + 38, "Школа «Языковой портал»", size=19, weight=700, fill=INK, anchor="middle"))

    actors_y = 438
    parts.append(actor(185, actors_y, "Клиент", "пользователь сайта"))
    parts.append(actor(1630, actors_y, "Менеджер", "сотрудник школы"))

    # Используем линии-ассоциации (рисуются до эллипсов)
    client_start = (213, actors_y + 60)
    manager_start = (1601, actors_y + 60)
    client_uс = [
        (620, 270),  # Выбрать курс и тариф
        (640, 400),  # Оформить заявку
        (615, 530),  # Указать ФИО...
        (605, 650),  # Оплатить
        (625, 770),  # Предоставить документ
        (625, 925),  # Получить сертификат
    ]
    manager_uc = [
        (1210, 270),  # Уточнить детали
        (1200, 400),  # Проверить оплату
        (1220, 530),  # Записать на курс
        (1210, 650),  # Вести учёт
        (1180, 770),  # Вести списки групп
        (1170, 925),  # Уведомить
    ]
    for tx, ty in client_uс:
        parts.append(f'<line x1="{client_start[0]}" y1="{client_start[1]}" x2="{tx - 150}" y2="{ty}" stroke="#61756C" stroke-width="1.7"/>')
    for tx, ty in manager_uc:
        parts.append(f'<line x1="{manager_start[0]}" y1="{manager_start[1]}" x2="{tx + 150}" y2="{ty}" stroke="#61756C" stroke-width="1.7"/>')

    # прецеденты клиента
    parts.append(use_case(620, 270, 168, 40, "Выбрать курс и тариф", CORAL_L, "#C86E4B"))
    parts.append(use_case(640, 400, 195, 46, "Оформить заявку на обучение", CORAL_L, "#C86E4B"))
    parts.append(use_case(615, 530, 192, 42, "Указать ФИО, телефон и email", "#FDF7F2", "#C86E4B"))
    parts.append(use_case(605, 650, 155, 40, "Оплатить обучение", CORAL_L, "#C86E4B"))
    parts.append(use_case(625, 770, 200, 42, "Предоставить платёжный документ", "#FDF7F2", "#C86E4B"))
    parts.append(use_case(625, 925, 166, 40, "Получить сертификат", CORAL_L, "#C86E4B"))

    # прецеденты менеджера
    parts.append(use_case(1210, 270, 198, 42, "Уточнить детали по телефону", SAGE_L, "#4E897B"))
    parts.append(use_case(1200, 400, 195, 42, "Проверить оплату и документ", "#F4FAF7", "#4E897B"))
    parts.append(use_case(1220, 530, 198, 42, "Записать слушателя на курс", SAGE_L, "#4E897B"))
    parts.append(use_case(1210, 650, 185, 40, "Вести учёт слушателей", SAGE_L, "#4E897B"))
    parts.append(use_case(1180, 770, 158, 40, "Вести списки групп", SAGE_L, "#4E897B"))
    parts.append(use_case(1170, 925, 260, 56, ["Отправить рассылку слушателям по email", "о переносе или отмене занятий"], SAGE_L, "#4E897B"))

    # отношения включения
    def include_arrow(x1: float, y1: float, x2: float, y2: float, lx: float, ly: float) -> str:
        return (
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{GREEN}" stroke-width="1.8" stroke-dasharray="7 6" marker-end="url(#arrow)"/>'
            + text(lx, ly, "«include»", size=12.5, weight=700, fill=GREEN, anchor="start", halo=True)
        )

    parts.append(include_arrow(625, 355, 622, 308, 640, 336))
    parts.append(include_arrow(622, 446, 616, 489, 636, 472))
    parts.append(include_arrow(1222, 489, 1207, 441, 1231, 470))

    # поясняющие заметки
    note_x, note_y = 78, 880
    parts.append(f'<rect x="{note_x}" y="{note_y}" width="270" height="138" rx="18" fill="{SUN_L}" stroke="{SUN}" stroke-width="1.4"/>')
    parts.append(text(note_x + 20, note_y + 31, "Как читать схему", size=14, weight=700, fill=INK))
    parts.append(lines_block(note_x + 20, note_y + 56, [
        "Сплошная линия — актёр",
        "участвует в прецеденте.",
        "«include» — обязательный",
        "вложенный прецедент.",
    ], size=13.3, step=20, fill="#4A5D55"))

    # легенда
    ly = 1078
    parts.append(f'<line x1="58" y1="{ly}" x2="178" y2="{ly}" stroke="#61756C" stroke-width="1.7"/>')
    parts.append(text(190, ly + 4, "ассоциация", size=13.5, weight=500, fill=MUTED))
    parts.append(f'<line x1="300" y1="{ly}" x2="396" y2="{ly}" stroke="{GREEN}" stroke-width="1.8" stroke-dasharray="7 6" marker-end="url(#arrow)"/>')
    parts.append(text(408, ly + 4, "включение (include)", size=13.5, weight=500, fill=MUTED))
    parts.append(text(width - 58, ly + 4, "Источник: описание предметной области, задание 1", size=13, weight=400, fill=MUTED, anchor="end"))

    parts.append(f"""<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
    <path d="M 0 1 L 9 5 L 0 9" fill="none" stroke="{GREEN}" stroke-width="1.6" stroke-linejoin="round"/>
  </marker>
</defs>
""")
    parts.append("</svg>")
    (OUT / "use-case.svg").write_text("".join(parts), encoding="utf-8")
    print("use-case.svg")


# ---------------------------------------------------------------------------
# Диаграмма классов
# ---------------------------------------------------------------------------

CLASSES = {
    "client": {
        "name": "Клиент",
        "attrs": ["- idКлиента: int", "- ФИО: string", "- телефон: string", "- email: string"],
        "methods": ["+ выбратьКурс()", "+ оформитьЗаявку()", "+ оплатить()", "+ предоставитьДокумент()"],
        "fill": CORAL_L, "stroke": "#C86E4B",
    },
    "application": {
        "name": "Заявка",
        "attrs": ["- номер: string", "- ФИО: string", "- телефон: string", "- email: string", "- датаСоздания: date", "- статус: string"],
        "methods": ["+ проверить()", "+ сохранить()", "+ изменитьСтатус()"],
        "fill": "#FDF7F2", "stroke": "#C86E4B",
    },
    "manager": {
        "name": "Менеджер",
        "attrs": ["- idМенеджера: int", "- ФИО: string", "- телефон: string", "- email: string"],
        "methods": ["+ уточнитьДетали()", "+ записатьНаКурс()", "+ вестиУчёт()", "+ отправитьУведомление()"],
        "fill": SAGE_L, "stroke": "#4E897B",
    },
    "course": {
        "name": "Курс",
        "attrs": ["- idКурса: int", "- название: string", "- описание: string", "- изображение: string"],
        "methods": ["+ получитьТарифы()", "+ рассчитатьСтоимость()"],
        "fill": SUN_L, "stroke": "#BE9430",
    },
    "student": {
        "name": "Слушатель",
        "attrs": ["- idСлушателя: int", "- статус: string", "- датаЗачисления: date"],
        "methods": ["+ завершитьКурс()", "+ получитьСертификат()"],
        "fill": CORAL_L, "stroke": "#C86E4B",
    },
    "payment": {
        "name": "Платёж",
        "attrs": ["- idПлатежа: int", "- сумма: int", "- дата: date", "- номерДокумента: string", "- статус: string"],
        "methods": ["+ подтвердить()", "+ отклонить()"],
        "fill": "#FDF7F2", "stroke": "#C86E4B",
    },
    "group": {
        "name": "Группа",
        "attrs": ["- idГруппы: int", "- название: string", "- график: string", "- вместимость: int", "- статус: string"],
        "methods": ["+ добавитьСлушателя()", "+ перенестиЗанятие()", "+ уведомить()"],
        "fill": SAGE_L, "stroke": "#4E897B",
    },
    "price": {
        "name": "ЦенаТарифа",
        "stereotype": "«ассоциативный класс»",
        "attrs": ["- ценаЗаЗанятие: int"],
        "methods": ["+ итог(занятия, длительность): int"],
        "fill": SUN_L, "stroke": "#BE9430",
    },
    "certificate": {
        "name": "Сертификат",
        "attrs": ["- idСертификата: int", "- номер: string", "- датаВыдачи: date"],
        "methods": ["+ сформировать()", "+ выдать()"],
        "fill": SUN_L, "stroke": "#BE9430",
    },
    "enrollment": {
        "name": "ЗаписьНаКурс",
        "attrs": ["- idЗаписи: int", "- датаЗачисления: date", "- статус: string"],
        "methods": ["+ активировать()", "+ завершить()"],
        "fill": SUN_L, "stroke": "#BE9430",
    },
    "notification": {
        "name": "Уведомление",
        "attrs": ["- idУведомления: int", "- тип: string", "- тема: string", "- текст: string", "- датаОтправки: date"],
        "methods": ["+ сформировать()", "+ отправить()"],
        "fill": SAGE_L, "stroke": "#4E897B",
    },
    "tariff": {
        "name": "Тариф",
        "attrs": ["- idТарифа: int", "- код: string", "- название: string", "- описание: string"],
        "methods": ["+ ценаДля(курс): int"],
        "fill": SUN_L, "stroke": "#BE9430",
    },
}

W = 400
HEADER_H = 50
HEADER_ST_H = 64
ATTR_LINE = 22
ATTR_PAD_TOP = 20


def class_height(data: dict) -> int:
    header = HEADER_ST_H if data.get("stereotype") else HEADER_H
    attr_h = 14 + len(data["attrs"]) * ATTR_LINE + 4
    method_h = 14 + len(data["methods"]) * ATTR_LINE + 6
    return header + attr_h + method_h


def class_box(x: int, y: int, data: dict) -> str:
    h = class_height(data)
    header = HEADER_ST_H if data.get("stereotype") else HEADER_H
    attr_h = 14 + len(data["attrs"]) * ATTR_LINE + 4
    fill = data["fill"]
    stroke = data["stroke"]
    out = [f'<rect x="{x}" y="{y}" width="{W}" height="{h}" rx="16" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>']
    out.append(f'<path d="M{x + 16} {y} H{x + W - 16} Q{x + W} {y} {x + W} {y + 16} V{y + header} H{x} V{y + 16} Q{x} {y} {x + 16} {y} Z" fill="{PAPER}" opacity="0.58"/>')
    if data.get("stereotype"):
        out.append(text(x + W / 2, y + 21, data["stereotype"], size=12, weight=600, fill=stroke, anchor="middle"))
        out.append(text(x + W / 2, y + 48, data["name"], size=21, weight=700, fill=INK, anchor="middle"))
    else:
        out.append(text(x + W / 2, y + 32, data["name"], size=22, weight=700, fill=INK, anchor="middle"))
    out.append(f'<line x1="{x}" y1="{y + header}" x2="{x + W}" y2="{y + header}" stroke="{stroke}" stroke-width="1.3" opacity="0.65"/>')
    attr_y = y + header + ATTR_PAD_TOP
    for row in data["attrs"]:
        out.append(text(x + 16, attr_y, row, size=15.3, weight=450, fill=INK))
        attr_y += ATTR_LINE
    sep_y = y + header + attr_h
    out.append(f'<line x1="{x}" y1="{sep_y}" x2="{x + W}" y2="{sep_y}" stroke="{stroke}" stroke-width="1.3" opacity="0.65"/>')
    method_y = sep_y + 20
    for row in data["methods"]:
        out.append(text(x + 16, method_y, row, size=15.3, weight=450, fill=INK))
        method_y += ATTR_LINE
    return "".join(out)


def relation(
    points: list[tuple[float, float]],
    label: str | None,
    label_pos: tuple[float, float] | None = None,
    m1: str | None = None,
    m1_pos: tuple[float, float] | None = None,
    m2: str | None = None,
    m2_pos: tuple[float, float] | None = None,
    dashed: bool = False,
    arrow: bool = False,
) -> str:
    d = " ".join(("M" if i == 0 else "L") + f" {px:.1f} {py:.1f}" for i, (px, py) in enumerate(points))
    dash = ' stroke-dasharray="7 6"' if dashed else ""
    marker = ' marker-end="url(#class-arrow)"' if arrow else ""
    out = [f'<path d="{d}" fill="none" stroke="#4E625A" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"{dash}{marker}/>']
    if label and label_pos:
        out.append(text(label_pos[0], label_pos[1], label, size=13.2, weight=650, fill=GREEN, anchor="middle", halo=True))
    for value, pos in ((m1, m1_pos), (m2, m2_pos)):
        if value and pos:
            out.append(text(pos[0], pos[1], value, size=13.1, weight=700, fill=INK, anchor="middle", halo=True))
    return "".join(out)


def make_class_diagram() -> None:
    width, height = 2000, 1400
    parts = [svg_start(width, height, "Диаграмма классов школы «Языковой портал»")]
    parts.append(header(width, "ЗАДАНИЕ 1 · UML · КЛАССЫ", "Диаграмма классов",
                        "Школа иностранных языков «Языковой портал»: участники, заявки, оплата, обучение и уведомления"))

    x = [50, 550, 1050, 1550]
    y = [130, 560, 970]
    positions = {
        "client": (x[0], y[0]),
        "application": (x[1], y[0]),
        "manager": (x[2], y[0]),
        "course": (x[3], y[0]),
        "student": (x[0], y[1]),
        "payment": (x[1], y[1]),
        "group": (x[2], y[1]),
        "price": (x[3], y[1]),
        "certificate": (x[0], y[2]),
        "enrollment": (x[1], y[2]),
        "notification": (x[2], y[2]),
        "tariff": (x[3], y[2]),
    }

    # Связи рисуем под классами.
    # 1. Клиент — Заявка
    parts.append(relation([(450, 245), (550, 245)], "создаёт", (500, 231), "1", (462, 267), "0..*", (530, 267)))
    # 2. Заявка — Менеджер
    parts.append(relation([(950, 245), (1050, 245)], "обрабатывает", (1000, 231), "0..*", (965, 267), "1", (1034, 267)))
    # 3. Клиент — Платёж (ортогонально через коридор между колонками)
    parts.append(relation([(450, 360), (500, 360), (500, 680), (550, 680)], "оплачивает", (500, 548), "1", (462, 382), "0..*", (530, 657)))
    # 4. Заявка — Платёж
    parts.append(relation([(700, 416), (700, 560)], "оплата по заявке", (714, 486), "1", (716, 440), "0..*", (684, 544)))
    # 5. Менеджер — Платёж
    parts.append(relation([(1050, 330), (900, 560)], "проверяет", (1000, 470), "1", (1038, 352), "0..*", (875, 549)))
    # 6. Клиент <|— Слушатель
    parts.append(relation([(250, 560), (250, 394)], None, None, None, None, None, None))
    parts.append(f'<path d="M 250 394 L 234 414 L 266 414 Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>')
    # 7. Слушатель — Сертификат
    parts.append(relation([(250, 758), (250, 970)], "получает", (270, 877), "1", (270, 788), "0..*", (233, 951)))
    # 8. Слушатель — ЗаписьНаКурс (входит в левую грань, чтобы не перекрывать верхний узел)
    parts.append(relation([(420, 758), (550, 1060)], "записывается", (505, 930), "1", (438, 780), "0..*", (530, 1035)))
    # 9. Группа — ЗаписьНаКурс
    parts.append(relation([(1120, 824), (880, 970)], "объединяет", (1000, 884), "0..1", (1125, 852), "0..*", (900, 951)))
    # 10. Курс — Группа
    parts.append(relation([(1550, 320), (1380, 560)], "включает", (1480, 430), "1", (1540, 296), "0..*", (1364, 536)))
    # 11. Менеджер — Группа
    parts.append(relation([(1250, 394), (1250, 560)], "курирует", (1234, 486), "1", (1233, 420), "0..*", (1233, 545)))
    # 12. Заявка — Курс (ортогональный маршрут под первым рядом)
    parts.append(relation([(800, 416), (800, 470), (1680, 470), (1680, 350)], "выбранный курс", (1400, 456), "0..*", (835, 438), "1", (1663, 368)))
    # 13. Менеджер — Уведомление (маршрут по коридору между 2 и 3 колонками)
    parts.append(relation([(1050, 345), (1000, 345), (1000, 1080), (1050, 1080)], "создаёт", (988, 750), "1", (1042, 370), "0..*", (1035, 1060)))
    # 14. Группа — Уведомление
    parts.append(relation([(1250, 824), (1250, 970)], "по группе", (1268, 900), "0..1", (1233, 850), "0..*", (1233, 953)))
    # 15. Курс — ЗаписьНаКурс (нижний объход по коридору и между рядами)
    parts.append(relation([(1550, 260), (1500, 260), (1500, 850), (800, 850), (800, 970)], "содержит", (1170, 837), "1", (1540, 282), "0..*", (800, 951)))
    # 16. Курс — Сертификат (внешний правый обход)
    parts.append(relation([(1950, 275), (1978, 275), (1978, 920), (430, 920), (430, 970)], "по курсу", (700, 907), "1", (1956, 299), "0..*", (448, 951)))
    # 17. Курс — ЦенаТарифа
    parts.append(relation([(1750, 350), (1750, 560)], "цены", (1767, 464), "1", (1733, 376), "1..*", (1733, 545)))
    # 18. Тариф — ЦенаТарифа
    parts.append(relation([(1750, 706), (1750, 970)], "определяет", (1768, 844), "1", (1733, 732), "0..*", (1733, 953)))

    # Классы
    for key, (cx, cy) in positions.items():
        parts.append(class_box(cx, cy, CLASSES[key]))

    # Подпись над ассоциативным классом
    parts.append(text(1750, 540, "цена задаётся для пары «курс × тариф»", size=12.5, weight=600, fill=MUTED, anchor="middle", halo=True))

    # Легенда
    lx, ly = 58, 1327
    parts.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 64}" y2="{ly}" stroke="#4E625A" stroke-width="1.8"/>')
    parts.append(text(lx + 74, ly + 4, "ассоциация", size=13, weight=500, fill=MUTED))
    parts.append(f'<line x1="{lx + 185}" y1="{ly}" x2="{lx + 249}" y2="{ly}" stroke="#4E625A" stroke-width="1.8"/>')
    parts.append(f'<path d="M {lx + 185} {ly} L {lx + 203} {ly - 9} L {lx + 203} {ly + 9} Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/>')
    parts.append(text(lx + 259, ly + 4, "наследование", size=13, weight=500, fill=MUTED))
    parts.append(text(lx + 400, ly + 4, "1", size=13.3, weight=700, fill=INK))
    parts.append(text(lx + 416, ly + 4, "/", size=13, weight=400, fill=MUTED))
    parts.append(text(lx + 432, ly + 4, "0..*", size=13.3, weight=700, fill=INK))
    parts.append(text(lx + 477, ly + 4, "— кратность", size=13, weight=500, fill=MUTED))
    parts.append(f'<rect x="{lx + 615}" y="{ly - 11}" width="20" height="20" rx="5" fill="{SUN_L}" stroke="#BE9430" stroke-width="1.2"/>')
    parts.append(text(lx + 645, ly + 4, "ЦенаТарифа — ассоциативный класс", size=13, weight=500, fill=MUTED))
    parts.append(text(width - 58, ly + 4, "Полный состав полей — в database/schema.sql", size=13, weight=400, fill=MUTED, anchor="end"))

    parts.append(f"""<defs>
  <marker id="class-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
    <path d="M 0 1 L 9 5 L 0 9" fill="none" stroke="{GREEN}" stroke-width="1.6" stroke-linejoin="round"/>
  </marker>
</defs>
""")
    parts.append("</svg>")
    (OUT / "class-diagram.svg").write_text("".join(parts), encoding="utf-8")
    print("class-diagram.svg")


if __name__ == "__main__":
    make_use_case()
    make_class_diagram()
