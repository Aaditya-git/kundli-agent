"""North Indian kundli as SVG.

The North Indian layout fixes the houses and moves the signs: house 1 is
always the top-centre diamond, and houses run counter-clockwise from it. Each
house shows the number of the rashi it holds (1 Mesha to 12 Meena) and the
grahas in it, written short (सू, चं, मं ...) as in printed kundlis. A table
beside the chart gives full names, degrees and nakshatras.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

from . import labels
from .chart import Chart
from .grahas import GRAHAS
from .nakshatra import nakshatra_of

SIZE = 480  # chart square, px
PAD = 20
TABLE_W = 400
FONT = "'Noto Sans Devanagari', 'Kohinoor Devanagari', Mangal, 'Nirmala UI', sans-serif"
INK = "#5b1a12"
LINE = "#a0522d"
PAPER = "#fffaf0"
LAGNA_FILL = "#fde7c4"
VAKRI = "#b03a2e"


def _house_shapes(w: float) -> dict[int, list[tuple[float, float]]]:
    h = w / 2
    q = w / 4
    c = (h, h)
    return {
        1: [(h, 0), (q, q), c, (3 * q, q)],
        2: [(0, 0), (h, 0), (q, q)],
        3: [(0, 0), (q, q), (0, h)],
        4: [(0, h), (q, q), c, (q, 3 * q)],
        5: [(0, h), (q, 3 * q), (0, w)],
        6: [(0, w), (q, 3 * q), (h, w)],
        7: [(h, w), (q, 3 * q), c, (3 * q, 3 * q)],
        8: [(h, w), (3 * q, 3 * q), (w, w)],
        9: [(w, w), (3 * q, 3 * q), (w, h)],
        10: [(w, h), (3 * q, 3 * q), c, (3 * q, q)],
        11: [(w, h), (3 * q, q), (w, 0)],
        12: [(w, 0), (3 * q, q), (h, 0)],
    }


# Where each house's contents and rashi number go, in quarter-widths (q).
# Diamonds hold rows; top and bottom triangles are wide and short; side
# triangles are tall and narrow, so their grahas stack in a column.
_ANCHORS = {
    1: ("diamond", (2, 1), (2, 1.75)),
    4: ("diamond", (1, 2), (1.75, 2)),
    7: ("diamond", (2, 3), (2, 2.25)),
    10: ("diamond", (3, 2), (2.25, 2)),
    2: ("wide", (1, 0.36), (1, 0.8)),
    12: ("wide", (3, 0.36), (3, 0.8)),
    6: ("wide", (1, 3.64), (1, 3.2)),
    8: ("wide", (3, 3.64), (3, 3.2)),
    3: ("tall", (0.36, 1), (0.8, 1)),
    5: ("tall", (0.36, 3), (0.8, 3)),
    11: ("tall", (3.64, 1), (3.2, 1)),
    9: ("tall", (3.64, 3), (3.2, 3)),
}


def _layout(kind: str, count: int) -> tuple[int, int]:
    """(tokens per row, font size) for a house shape and number of tokens."""
    if kind == "diamond":
        return (1 if count <= 3 else 2 if count <= 6 else 3), (15 if count <= 4 else 13)
    if kind == "wide":
        return (2 if count <= 4 else 3), (14 if count <= 4 else 12)
    return (1 if count <= 5 else 2), (14 if count <= 4 else 12)


def _text(x, y, s, size=14, fill=INK, weight="normal", anchor="middle"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" dominant-baseline="middle">'
            f"{escape(s)}</text>")


def _graha_token(chart: Chart, key: str, lang: str, deva_digits: bool) -> tuple[str, str]:
    g = chart.grahas[key]
    deg = labels.digits(int(g.degree_in_rashi), deva_digits)
    token = f"{labels.GRAHA_SHORT[key]}{deg}"
    if g.retrograde and key not in ("rahu", "ketu"):
        token += f"({labels.word('vakri_short', lang)})"
        return token, VAKRI
    return token, INK


def _house_contents(chart: Chart, house: int, lang: str, deva_digits: bool):
    tokens = []
    if house == 1:
        deg = labels.digits(int(chart.lagna % 30), deva_digits)
        tokens.append((f"{labels.word('lagna_short', lang)}{deg}", VAKRI))
    tokens += [_graha_token(chart, k, lang, deva_digits) for k in chart.occupants(house)]
    return tokens


def chart_svg(chart: Chart, lang: str = "hi", devanagari_digits: bool = True,
              with_table: bool = True) -> str:
    labels.check(lang)
    w = SIZE
    shapes = _house_shapes(w)
    lagna_rashi = chart.lagna_rashi
    parts: list[str] = []

    for house, pts in shapes.items():
        fill = LAGNA_FILL if house == 1 else PAPER
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        parts.append(f'<polygon class="house" data-house="{house}" points="{poly}" '
                     f'fill="{fill}" stroke="{LINE}" stroke-width="1.5"/>')

    q = w / 4
    for house, (kind, (ax, ay), (nx, ny)) in _ANCHORS.items():
        rashi_index = (lagna_rashi + house - 1) % 12
        parts.append(_text(nx * q, ny * q, labels.digits(rashi_index + 1, devanagari_digits),
                           size=13, fill=LINE, weight="bold"))
        tokens = _house_contents(chart, house, lang, devanagari_digits)
        if not tokens:
            continue
        per_row, size = _layout(kind, len(tokens))
        rows = [tokens[i:i + per_row] for i in range(0, len(tokens), per_row)]
        line_h = size + 4
        col_w = size * 2.7
        top = ay * q - (len(rows) - 1) * line_h / 2
        if kind == "wide" and ay < 2:  # top triangles widen upward: keep rows near the top
            top = max(top, size)
        for r, row in enumerate(rows):
            left = ax * q - (len(row) - 1) * col_w / 2
            for i, (tok, colour) in enumerate(row):
                parts.append(_text(left + i * col_w, top + r * line_h, tok,
                                   size=size, fill=colour))

    title = labels.word("title", lang)
    body = "\n".join(parts)
    chart_group = (f'<g transform="translate({PAD},{PAD + 30})">'
                   f'<rect width="{w}" height="{w}" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>'
                   f"\n{body}\n</g>")
    header = _text(PAD + w / 2, PAD + 12, title, size=20, weight="bold")
    total_w = PAD * 2 + w + (TABLE_W + PAD if with_table else 0)
    total_h = PAD * 2 + w + 30
    table = _table(chart, lang, devanagari_digits, x=PAD * 2 + w, y=PAD + 30) if with_table else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" '
            f'viewBox="0 0 {total_w} {total_h}" font-family="{FONT}">'
            f'<rect width="100%" height="100%" fill="{PAPER}"/>'
            f"{header}\n{chart_group}\n{table}</svg>")


def _dms(deg: float, deva: bool) -> str:
    # Truncate, never round: 29 deg 59.9' must not print as 30 deg 00'.
    total = int(deg * 60)
    d, m = divmod(total, 60)
    return labels.digits(f"{d}°{m:02d}'", deva)


def _table(chart: Chart, lang: str, deva: bool, x: float, y: float) -> str:
    cols = [(0, labels.word("graha", lang)), (78, labels.word("rashi", lang)),
            (160, labels.word("degree", lang)), (225, labels.word("nakshatra", lang)),
            (355, labels.word("house", lang))]
    out = [f'<g transform="translate({x},{y})">']
    for cx, head in cols:
        out.append(_text(cx, 12, head, size=14, weight="bold", anchor="start"))
    out.append(f'<line x1="0" y1="26" x2="{TABLE_W - 10}" y2="26" stroke="{LINE}"/>')

    rows = [("lagna", chart.lagna, 1, False)]
    rows += [(k, chart.grahas[k].longitude, chart.house(k),
              chart.grahas[k].retrograde and k not in ("rahu", "ketu")) for k in GRAHAS]
    for i, (key, lon, house, vakri) in enumerate(rows):
        ty = 46 + i * 26
        name = labels.word("lagna", lang) if key == "lagna" else labels.graha(key, lang)
        if vakri:
            name += f" ({labels.word('vakri_short', lang)})"
        nak = nakshatra_of(lon)
        cells = [name, labels.rashi(int(lon // 30)), _dms(lon % 30, deva),
                 f"{nak.name} {labels.digits(nak.pada, deva)}", labels.digits(house, deva)]
        colour = VAKRI if vakri else INK
        for (cx, _), cell in zip(cols, cells):
            out.append(_text(cx, ty, cell, size=13, fill=colour, anchor="start"))
    # Prefer a Devanagari spelling of the place when the gazetteer has one.
    deva_names = sorted(chart.place.devanagari, key=len)
    place = deva_names[0] if deva_names else chart.place.name
    when = labels.digits(f"{chart.birth_date.strftime('%d-%m-%Y')} "
                         f"{chart.birth_time.strftime('%H:%M')}", deva)
    out.append(_text(0, 46 + len(rows) * 26 + 14, f"{labels.word('birth', lang)}: {when}, {place}",
                     size=12, anchor="start"))
    out.append("</g>")
    return "\n".join(out)
