"""Diskoria's reusable chrome, one function per painted component.

Each function takes a Canvas and a Palette and draws in logical (1x) coordinates,
so the numbers here can be read straight against diskoria/src.

Values marked MEASURED came off a reference capture with tools/probe.py. Values
marked CONFIRMED were read from the source and then verified by a scan.
"""

from __future__ import annotations

from dataclasses import dataclass

import theme
from core import egui
from core.canvas import Canvas
from core.layout import wrap_text  # noqa: F401  -- re-exported for scenes
from theme import Palette, RGBA, blend, with_alpha

EGUI_VERSION = theme.EGUI_VERSION

# egui's Spacing::item_spacing.y. Rows allocate 40px and egui inserts 3px
# between allocations, so the nav pitch is 43 -- MEASURED as the gap between
# the About and Settings rows (centres 791 and 834) and consistent with the
# selected row's own 377..417 extent.
ITEM_SPACING_Y = 3.0
NAV_PITCH = theme.NAV_ROW_H + ITEM_SPACING_Y

# MEASURED off sector-read-idle.png.
LOGO_BOX = (10.0, 44.0, 230.0, 256.0)     # the disk illustration
WORDMARK_MID_Y = 291.0                    # "Diskoria", centred
NAV_TOP_Y = 334.0                         # first top-nav row's top edge
NAV_BOTTOM_LAST_Y = 814.0                 # Settings row's top edge


@dataclass
class Shell:
    """Where each region of the window ended up, for scenes to draw into."""

    c: Canvas
    p: Palette
    win: tuple[float, float, float, float]
    content: tuple[float, float, float, float]   # the whole content pane
    body: tuple[float, float, float, float]      # the capped, centred column
    cursor: float = 0.0

    def x(self) -> float:
        return self.body[0]

    def right(self) -> float:
        return self.body[2]

    def width(self) -> float:
        return self.body[2] - self.body[0]


# ------------------------------------------------------------------- the shell


def window_base(c: Canvas, p: Palette) -> tuple[float, float, float, float]:
    """The frameless window. No drop shadow: unlike Simulacra these mockups are
    full-bleed, because Diskoria's window is what the reader sees maximised."""
    win = (0.0, 0.0, theme.WINDOW_W, theme.WINDOW_H)
    c.rect(win, fill=p.bg_sec)
    return win


def titlebar(c: Canvas, p: Palette, win, *, hovered: str | None = None) -> None:
    """chrome.rs:344-500 -- the accent New Window button plus the glyph trio.

    CONFIRMED by scan: the New Window button is 126 wide and accent-filled, and
    the three 46px glyph buttons sit on their own #121212 strip, not on the
    titlebar colour.
    """
    x0, y0, x1, _ = win
    h = theme.TITLEBAR_H
    trio_w = theme.BTN_W * 3
    trio_left = x1 - trio_w
    new_left = trio_left - theme.NEWWIN_W

    # The accent button. Bottom-left corner rounds so the button and the trio
    # read as one pill (chrome.rs:420 -- CornerRadius { nw:0, ne:0, sw:8, se:0 }).
    fill = p.accent
    if hovered == "newwin":
        fill = tuple(min(255, v + 20) for v in p.accent[:3]) + (255,)
    c.rect((new_left, y0, trio_left, y0 + h), fill=fill,
           radius=theme.NEWWIN_CORNER, corners=(False, False, False, True))
    c.icon_label((new_left + 22.0, y0 + h / 2.0), "WINDOW_PLUS", "New Window",
                 15.0, 12.5, p.txt_on_accent, gap=7.0)

    # The contrast strip behind the glyph buttons (chrome.rs:466-473).
    c.rect((trio_left, y0, x1, y0 + h), fill=p.caption_strip)

    if hovered in ("min", "max", "close"):
        idx = {"min": 0, "max": 1, "close": 2}[hovered]
        bx = trio_left + theme.BTN_W * idx
        c.rect((bx, y0, bx + theme.BTN_W, y0 + h),
               fill=theme.CLOSE_HOVER_BG if hovered == "close" else p.hover)

    # Minimise: a single 10px rule. Maximise: an 8px square outline.
    # Close: two crossed strokes. Drawn as geometry, as the app does -- these
    # are painter calls in chrome.rs:485-520, not glyphs from a font.
    mid_y = y0 + h / 2.0
    mc = trio_left + theme.BTN_W * 0.5
    c.line((mc - 5.0, mid_y), (mc + 5.0, mid_y), p.txt_pri, 1.5)

    xc = trio_left + theme.BTN_W * 1.5
    c.rect((xc - 4.0, mid_y - 4.0, xc + 4.0, mid_y + 4.0), outline=p.txt_pri,
           width=1.5)

    cc = trio_left + theme.BTN_W * 2.5
    fg = theme.WHITE if hovered == "close" else p.txt_pri
    c.line((cc - 5.0, mid_y - 5.0), (cc + 5.0, mid_y + 5.0), fg, 1.5)
    c.line((cc + 5.0, mid_y - 5.0), (cc - 5.0, mid_y + 5.0), fg, 1.5)


def sidebar(c: Canvas, p: Palette, win, active: str, *,
            alt_held: bool = False, locked: str | None = None) -> None:
    """app.rs:3720-3800 -- logo, wordmark, top nav, pinned bottom nav.

    `locked` names the page whose test is running: every other row greys out,
    because a running test pins you to its page.
    """
    x0, y0, _, y1 = win
    right = x0 + theme.SIDE_PANEL_W
    c.rect((x0, y0, right, y1), fill=p.sb_bg)

    c.image("logo", LOGO_BOX)

    # The wordmark is drawn by the app as text, sized to fill the panel width.
    c.text(((x0 + right) / 2.0, WORDMARK_MID_Y), "Diskoria", "bold", 38.0,
           p.txt_pri, anchor="mm")

    y = NAV_TOP_Y
    for key, label, icon, mnemonic in theme.NAV_TOP:
        nav_row(c, p, (x0, y, right, y + theme.NAV_ROW_H), label, icon,
                selected=(key == active), alt_held=alt_held, mnemonic=mnemonic,
                dimmed=(locked is not None and key != locked))
        y += NAV_PITCH

    y = NAV_BOTTOM_LAST_Y - NAV_PITCH * (len(theme.NAV_BOTTOM) - 1)
    for key, label, icon, mnemonic in theme.NAV_BOTTOM:
        nav_row(c, p, (x0, y, right, y + theme.NAV_ROW_H), label, icon,
                selected=(key == active), alt_held=alt_held, mnemonic=mnemonic,
                dimmed=(locked is not None and key != locked))
        y += NAV_PITCH


def nav_row(c: Canvas, p: Palette, box, label: str, icon: str, *,
            selected: bool = False, hovered: bool = False,
            dimmed: bool = False, alt_held: bool = False,
            mnemonic: str = "") -> None:
    x0, y0, x1, y1 = box
    mid = (y0 + y1) / 2.0

    if selected:
        # MEASURED. See theme.nav_selected_bg -- linear-light composite, not the
        # alpha the source states.
        c.rect(box, fill=p.nav_selected_bg())
        c.rect((x0, y0, x0 + theme.NAV_SELECT_BAR_W, y1), fill=p.accent)
    elif hovered:
        c.rect(box, fill=p.hover)

    icon_col = p.accent if selected else p.txt_sec
    text_col = p.txt_pri if selected else p.txt_sec
    if dimmed:
        icon_col = with_alpha(icon_col, 90)
        text_col = with_alpha(text_col, 90)

    c.text((x0 + theme.NAV_ICON_X, mid), theme.ICON[icon], "icon", 17.0,
           icon_col, anchor="mm")
    c.text((x0 + theme.NAV_TEXT_X, mid), label, "regular", 14.0, text_col,
           anchor="lm")

    if alt_held and mnemonic:
        _underline_mnemonic(c, (x0 + theme.NAV_TEXT_X, mid), label, mnemonic,
                            14.0, text_col)


def _underline_mnemonic(c: Canvas, xy, label: str, mnemonic: str,
                        size: float, colour: RGBA) -> None:
    """app.rs:88-113 -- while Alt is held, the mnemonic letter is underlined."""
    idx = label.find(mnemonic.upper())
    if idx < 0:
        return
    before = c.measure(label[:idx], "regular", size)
    w = c.measure(label[idx], "regular", size)
    y = xy[1] + size * 0.46
    c.line((xy[0] + before, y), (xy[0] + before + w, y), colour, 1.0)


def content_pane(c: Canvas, p: Palette, win) -> Shell:
    """The content column: capped at MAX_CONTENT_W and centred in the pane.

    CONFIRMED by scan -- at a 1280px window the card spans x 384..1136, i.e.
    content_x = 240 + (1040-800)/2 = 360, plus a 24px margin.
    """
    x0, y0, x1, y1 = win
    left = x0 + theme.SIDE_PANEL_W
    top = y0 + theme.TITLEBAR_H
    c.rect((left, top, x1, y1), fill=p.bg_sec)

    full_w = x1 - left
    col_w = min(full_w, theme.MAX_CONTENT_W)
    col_x = left + (full_w - col_w) / 2.0
    body = (col_x + theme.CONTENT_MARGIN, top + 20.0,
            col_x + col_w - theme.CONTENT_MARGIN, y1 - 20.0)
    sh = Shell(c=c, p=p, win=win, content=(left, top, x1, y1), body=body)
    sh.cursor = body[1]
    return sh


# ------------------------------------------------------------------ page parts


def page_header(c: Canvas, p: Palette, sh: Shell, title: str,
                subtitle: str | None = None, *, action: str | None = None,
                action_icon: str | None = None) -> None:
    """The page title, its grey subtitle, and an optional right-aligned button."""
    y = sh.cursor
    c.text((sh.x(), y), title, "regular", 28.0, p.txt_pri, anchor="la")
    if action:
        bw, bh = 106.0, 34.0
        bx = sh.right() - bw
        c.rect((bx, y + 2.0, bx + bw, y + 2.0 + bh), fill=p.bg_pri,
               radius=6.0, outline=p.border, width=1.0)
        if action_icon:
            c.icon_label((bx + 14.0, y + 2.0 + bh / 2.0), action_icon, action,
                         14.0, 13.0, p.txt_pri, gap=7.0)
        else:
            c.text((bx + bw / 2.0, y + 2.0 + bh / 2.0), action, "regular", 13.0,
                   p.txt_pri, anchor="mm")
    y += 36.0
    if subtitle:
        c.text((sh.x(), y), subtitle, "regular", 13.0, p.txt_sec, anchor="la")
        y += 22.0
    sh.cursor = y + 20.0


def card(c: Canvas, p: Palette, box, *, fill: RGBA | None = None) -> None:
    c.rect(box, fill=fill or p.bg_pri, radius=theme.CARD_RADIUS)


def section_label(c: Canvas, p: Palette, sh: Shell, text: str,
                  badge: str | None = None) -> None:
    """A small grey heading above a card, with an optional right-hand pill."""
    c.text((sh.x(), sh.cursor), text, "regular", 13.0, p.txt_sec, anchor="la")
    if badge:
        bw = c.measure(badge, "bold", 10.0) + 18.0
        bx = sh.right() - bw
        c.rect((bx, sh.cursor - 2.0, bx + bw, sh.cursor + 15.0),
               fill=p.success, radius=8.0)
        c.text((bx + bw / 2.0, sh.cursor + 6.5), badge, "bold", 10.0,
               theme.WHITE, anchor="mm")
    sh.cursor += 22.0


def primary_button(c: Canvas, p: Palette, box, label: str, *,
                   danger: bool = False) -> None:
    """The big Start/Stop button. Stop is danger red; Start takes the accent."""
    fill = p.danger if danger else p.accent
    c.rect(box, fill=fill, radius=6.0)
    fg = theme.WHITE if danger else p.txt_on_accent
    c.text(((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0), label,
           "bold", 15.0, fg, anchor="mm")


def refresh_button(c: Canvas, p: Palette, centre, *, busy: bool = False) -> None:
    """drive_selector.rs -- the icon-only refresh, greyed while it works."""
    col = with_alpha(p.txt_sec, 90) if busy else p.txt_sec
    c.text(centre, theme.ICON["REFRESH"], "icon", 19.0, col, anchor="mm")


def drive_combo(c: Canvas, p: Palette, box, title: str, chips, *,
                disabled: bool = False) -> None:
    """drive_selector.rs `two_row_combo` -- title line, then a row of chips.

    `chips` is [(label, kind)] where kind is "size" | "media" | "bus".

    Chip colours are FIXED per media/bus kind (drive_selector.rs:42-69), NOT
    derived from the accent. NVMe's purple happens to equal the default accent,
    which makes it look accent-derived; change the accent and the chips stay.

    The size chip inverts the theme -- bg = txt_pri, fg = bg_pri -- so on dark it
    is a white pill, the brightest thing in the row.
    """
    x0, y0, x1, y1 = box
    c.rect(box, fill=p.bg_pri, radius=6.0)
    # The focus/active underline the app draws along the bottom edge.
    c.line((x0 + 1, y1 - 1), (x1 - 1, y1 - 1), p.accent, 1.0)

    fg = with_alpha(p.txt_pri, 110) if disabled else p.txt_pri
    c.text((x0 + 12.0, y0 + 14.0), title, "regular", 14.0, fg, anchor="lm")

    cx = x0 + 12.0
    for label, kind in chips:
        w = c.measure(label, "regular", 12.0) + 18.0
        if kind == "size":
            fill, tc = p.txt_pri, p.bg_pri
        elif kind == "media":
            fill, tc = theme.CHIP_MEDIA[label], theme.WHITE
        else:
            fill, tc = theme.CHIP_BUS[label], theme.WHITE
        c.rect((cx, y0 + 26.0, cx + w, y0 + 46.0), fill=fill, radius=4.0)
        c.text((cx + w / 2.0, y0 + 36.0), label, "regular", 12.0, tc, anchor="mm")
        cx += w + 6.0

    # The dropdown chevron, drawn as two strokes.
    ax = x1 - 20.0
    ay = (y0 + y1) / 2.0
    c.line((ax - 5.0, ay - 2.5), (ax, ay + 2.5), p.txt_sec, 1.5)
    c.line((ax, ay + 2.5), (ax + 5.0, ay - 2.5), p.txt_sec, 1.5)


def kv_card(c: Canvas, p: Palette, sh: Shell, rows) -> float:
    """The drive-info card: bold label, plain value, one pair per line.

    `rows` is [(label, value, colour|None)].
    """
    h = 22.0 * len(rows) + 32.0
    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + h)
    card(c, p, box)
    y = sh.cursor + 22.0
    for label, value, colour in rows:
        c.text((sh.x() + theme.CARD_PAD_X, y), label, "bold", 13.0, p.txt_pri,
               anchor="lm")
        w = c.measure(label, "bold", 13.0)
        c.text((sh.x() + theme.CARD_PAD_X + w + 4.0, y), value, "regular", 13.0,
               colour or p.txt_pri, anchor="lm")
        y += 22.0
    sh.cursor = box[3] + theme.SECTION_GAP
    return sh.cursor


def tabs(c: Canvas, p: Palette, box, labels, selected: int) -> None:
    """The Sector Map / Performance Chart pair at the top of the viz card."""
    x0, y0, x1, y1 = box
    seg = (x1 - x0) / len(labels)
    for i, label in enumerate(labels):
        sx = x0 + seg * i
        on = i == selected
        c.text((sx + seg / 2.0, (y0 + y1) / 2.0), label, "regular", 13.0,
               p.txt_pri if on else p.txt_sec, anchor="mm")
        if on:
            c.line((sx + 14.0, y1 - 1.0), (sx + seg - 14.0, y1 - 1.0),
                   p.accent, 2.0)


def progress_card(c: Canvas, p: Palette, sh: Shell, pct: float,
                  stats) -> float:
    """PROGRESS, the bar, the percentage, then a row of labelled counters."""
    h = 92.0 + (26.0 if stats else 0.0)
    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + h)
    card(c, p, box)
    left = sh.x() + theme.CARD_PAD_X
    right = sh.right() - theme.CARD_PAD_X

    c.text((left, sh.cursor + 18.0), "PROGRESS", "regular", 10.5, p.txt_sec,
           anchor="lm")
    bar = (left, sh.cursor + 30.0, right, sh.cursor + 44.0)
    c.rect(bar, fill=p.bg_sec, radius=7.0)
    w = (bar[2] - bar[0]) * max(0.0, min(1.0, pct / 100.0))
    if w > 2:
        c.rect((bar[0], bar[1], bar[0] + w, bar[3]), fill=p.accent, radius=7.0)
    c.text((left, sh.cursor + 62.0), f"{pct:.1f}%", "bold", 15.0, p.txt_pri,
           anchor="lm")

    if stats:
        sx = left
        for label, value in stats:
            c.text((sx, sh.cursor + 92.0), label, "regular", 11.0, p.txt_sec,
                   anchor="lm")
            c.text((sx, sh.cursor + 108.0), value, "bold", 13.0, p.txt_pri,
                   anchor="lm")
            sx += 150.0
    sh.cursor = box[3] + theme.SECTION_GAP
    return sh.cursor


# Re-export the core widgets under this app's names, so scenes have one import.
button = egui.button
checkbox = egui.checkbox
text_field = egui.text_field
