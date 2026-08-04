"""The annotated interface tour for Home.

Numbered badges over a real page, with the legend in the prose rather than
burned into the image -- a legend inside the PNG cannot be corrected without
re-rendering, and cannot be read by anyone using a screen reader.
"""

from __future__ import annotations

import theme
import widgets as w
from core.canvas import Canvas
from theme import Palette

from scenes.shared import DISK0, drive_info_card, drive_picker, shell

# (number, x, y) in logical px.
#
# Badges sit BESIDE what they mark, never on top of it. A badge over the "New
# Window" caption or over a nav label hides the very words the legend is naming,
# which is the one mistake this kind of figure keeps making. Everything here is
# placed in a gutter: just below the title bar, just inside the sidebar's right
# edge, or in the empty column left of the content.
BADGES = [
    (1, 1079.0, 52.0),    # below the accent New Window button
    (2, 1211.0, 52.0),    # below the window-control strip
    # Just OUTSIDE the sidebar, level with the mark. Since 1.7.0 the brand
    # block is the app icon drawn at the panel's full inner width, so there is
    # no gutter left inside the sidebar at this height to put a badge in.
    (3, 262.0, 150.0),
    (4, 218.0, 404.0),    # sidebar right edge, level with the selected row
    (5, 218.0, 812.0),    # sidebar right edge, level with the bottom nav
    (6, 345.0, 110.0),    # left gutter, level with the page title
    (7, 345.0, 246.0),    # left gutter, level with the drive picker
    (8, 345.0, 390.0),    # left gutter, level with the content column
]


def _badge(c: Canvas, p: Palette, n: int, x: float, y: float) -> None:
    r = 15.0
    c.circle((x, y), r, fill=p.accent)
    c.circle((x, y), r, outline=theme.WHITE, width=2.0)
    c.text((x, y + 0.5), str(n), "bold", 15.0, p.txt_on_accent, anchor="mm")


def window_annotated(c: Canvas, p: Palette):
    sh = shell(c, p, "sector-read")
    w.page_header(c, p, sh, "Sector Read Test",
                  "Read-only scan — checks every sector for errors")
    drive_picker(c, p, sh, DISK0)
    drive_info_card(c, p, sh, DISK0)

    btn = (sh.x(), sh.cursor, sh.right(), sh.cursor + 46.0)
    w.primary_button(c, p, btn, "Start Test")

    # Dim everything slightly so the badges read as an overlay on the app
    # rather than as part of it.
    c.rect((0.0, 0.0, theme.WINDOW_W, theme.WINDOW_H), fill=(0, 0, 0, 60))
    for n, x, y in BADGES:
        _badge(c, p, n, x, y)


def alt_mnemonics(c: Canvas, p: Palette):
    """Alt held: each nav label underlines its mnemonic letter."""
    sh = shell(c, p, "sector-read", alt_held=True)
    w.page_header(c, p, sh, "Sector Read Test",
                  "Read-only scan — checks every sector for errors")
    drive_picker(c, p, sh, DISK0)
    drive_info_card(c, p, sh, DISK0)
    # Spotlight the sidebar, since the underlines are the whole point and they
    # are one pixel tall. Box the WHOLE nav block, not one row.
    c.spotlight([(0.0, 320.0, 240.0, 500.0), (0.0, 800.0, 240.0, 860.0)],
                ring=p.accent, radius=8.0)


SCENES = {
    "shell-window-annotated": window_annotated,
    "shell-alt-mnemonics": alt_mnemonics,
}
