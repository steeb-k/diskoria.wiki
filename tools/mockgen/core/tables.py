"""A hand-painted table: elastic columns, zebra rows, selection bar, empty state.

Takes explicit geometry rather than an app's layout cursor, and takes its
colours and metrics as a `TableStyle`, so the same code draws a backup list and
a SMART attribute list.

The zebra colours are the one thing that must be MEASURED per app rather than
derived: Simulacra's dark rows land at #262626 / #2B2B2B, one of which is darker
than its own panel fill -- not reproducible from `content_card_bg` at the alphas
its source suggests.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

from core.canvas import Canvas
from core.colors import RGBA, with_alpha


@dataclass(frozen=True)
class Column:
    header: str
    # None means "absorb the slack"; exactly one column usually does.
    width: float | None = None
    align: str = "l"          # "l" | "r"


@dataclass
class TableStyle:
    zebra: tuple[RGBA, RGBA]
    text: RGBA                 # first column
    muted: RGBA                # remaining columns and headers
    border: RGBA
    accent: RGBA
    empty_fill: RGBA
    pad_x: float = 14.0
    col_gap: float = 14.0
    radius: float = 8.0
    row_h: float = 42.0
    header_h: float = 24.0
    header_size: float = 11.0
    text_size: float = 14.0
    muted_size: float = 13.5
    min_elastic_w: float = 120.0
    # Width reserved before the first column for a per-row glyph.
    gutter_w: float = 0.0
    selection_alpha: int = 26


def table(c: Canvas, box, columns: Sequence[Column], rows: Sequence[Sequence],
          st: TableStyle, *, selected: int | None = None,
          empty_text: str = "",
          gutter: Callable[[Canvas, int, tuple[float, float]], None] | None = None
          ) -> float:
    """Draw the table into `box` (x0, y_top, x1, _) and return the bottom y.

    `gutter` is called per row with (canvas, row index, centre) to paint
    whatever sits in the reserved left column -- a status shield, an icon.
    """
    x0, y_top, x1 = box[0], box[1], box[2]
    pad, gap = st.pad_x, st.col_gap

    fixed = sum(col.width for col in columns if col.width) + st.gutter_w
    slack = (x1 - x0) - pad * 2 - gap * (len(columns) - 1) - fixed
    widths = [col.width if col.width else max(st.min_elastic_w, slack)
              for col in columns]

    # ------------------------------------------------------------- header
    hx = x0 + pad + st.gutter_w
    for col, wd in zip(columns, widths):
        tx = hx + (wd if col.align == "r" else 0.0)
        c.text((tx, y_top + st.header_h / 2.0), col.header.upper(), "bold",
               st.header_size, st.muted,
               anchor=("rm" if col.align == "r" else "lm"))
        hx += wd + gap
    y = y_top + st.header_h + 4.0

    # --------------------------------------------------------------- body
    n = max(1, len(rows))
    body_h = st.row_h * n
    c.rect((x0, y, x1, y + body_h), fill=st.zebra[0], radius=st.radius)

    if not rows:
        c.rect((x0, y, x1, y + st.row_h), fill=st.empty_fill, radius=st.radius)
        c.text(((x0 + x1) / 2.0, y + st.row_h / 2.0), empty_text, "regular",
               st.text_size, with_alpha(st.muted, 140), anchor="mm")
        return y + st.row_h + 8.0

    for i, row in enumerate(rows):
        ry = y + st.row_h * i
        last = i == len(rows) - 1
        corners = (i == 0, i == 0, last, last)
        c.rect((x0, ry, x1, ry + st.row_h), fill=st.zebra[i % 2],
               radius=st.radius, corners=corners)
        if selected == i:
            c.rect((x0, ry, x1, ry + st.row_h),
                   fill=with_alpha(st.accent, st.selection_alpha),
                   radius=st.radius, corners=corners)
            c.rect((x0 + 2, ry + 6, x0 + 5, ry + st.row_h - 6), fill=st.accent,
                   radius=2.0)
        cx = x0 + pad
        if gutter and st.gutter_w:
            gutter(c, i, (cx + 13.0, ry + st.row_h / 2.0))
            cx += st.gutter_w
        for j, (col, wd) in enumerate(zip(columns, widths)):
            colour = st.text if j == 0 else st.muted
            size = st.text_size if j == 0 else st.muted_size
            tx = cx + (wd if col.align == "r" else 0.0)
            c.text_fit((tx, ry + st.row_h / 2.0), str(row[j]), "regular", size,
                       colour, wd, anchor=("rm" if col.align == "r" else "lm"))
            cx += wd + gap

    c.rect((x0, y, x1, y + body_h), outline=st.border, width=1.0,
           radius=st.radius)
    return y + body_h + 8.0
