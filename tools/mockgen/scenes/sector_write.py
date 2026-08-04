"""Sector Write Test scenes -- the destructive page.

Every scene here is drawn, never captured from a running test. The app has a
--demo-confirm flag precisely so its confirmation dialog can be photographed
without arming a real write; these mockups do not even need that.

The invented target is DISK 2, the USB stick. A wiki screenshot of the
destructive test aimed at the machine's system drive teaches the wrong reflex.
"""

from __future__ import annotations

import theme
import widgets as w
from core import modals as cm
from core.canvas import Canvas
from core.charts import HeatRamp, heat_grid, heat_legend
from core.colors import black_alpha
from theme import Palette

from scenes.shared import DISK2, drive_info_card, drive_picker, shell
from scenes.sector_read import _blocks

RAMP = HeatRamp.diskoria()

# destructive.rs `warning_paras` -- four PARAGRAPHS, wrapped to the section
# width, not the pre-broken lines this file used to carry. KI-52 replaced the
# fixed breaks because they ran off the right edge once the window could be
# narrower than the longest sentence, truncating the data-loss warning itself.
GATE_PARAS = [
    ("This test will write data to every sector on the selected drive and "
     "immediately read it back to verify the write.", False),
    ("ALL EXISTING DATA ON THE DRIVE WILL BE PERMANENTLY DESTROYED. This "
     "operation cannot be undone.", True),
    ("Only proceed if you intend to wipe this device completely.", False),
    ("Do not select a drive that contains any data you wish to keep.", False),
]

# destructive.rs -- the key paragraph is Color32::from_rgb(231, 76, 60), which
# is the palette's Tango, not the danger red the result overlay uses.
GATE_KEY_RED = theme.hexc("E74C3C")


def gate(c: Canvas, p: Palette):
    """The blocker page. Shown every run -- the acknowledgement is never saved.

    Title, four paragraphs, and a full-width accent button. No subtitle and no
    warning glyph: the gate page paints its own title and goes straight into
    the paragraphs (destructive.rs), and the page's whole body IS the warning.
    """
    sh = shell(c, p, "sector-write")
    # The gate draws the title itself and then add_space(32) -- there is no
    # subtitle to push the body down, so it starts higher than other pages.
    c.text((sh.x(), sh.cursor), "Sector Write Test", "regular", 28.0, p.txt_pri,
           anchor="la")
    # MEASURED: the paragraphs' ink starts at 87 and runs on a 28px pitch
    # (a 14px line plus the app's 8px add_space, wrapped by page_text_line).
    y = sh.cursor + 34.0

    for para, is_key in GATE_PARAS:
        for line in w.wrap_text(c, para, "bold" if is_key else "regular", 14.0,
                                sh.width()):
            c.text((sh.x(), y), line, "bold" if is_key else "regular", 14.0,
                   GATE_KEY_RED if is_key else p.txt_sec, anchor="la")
            y += 20.0
        y += 8.0

    # The unlock button is the page's primary action, full width and accent
    # filled -- the same button the Start Test rows use, so a reader who has
    # seen one recognises the other.
    y += 11.0
    bh = 48.0
    c.rect((sh.x(), y, sh.right(), y + bh), fill=p.accent, radius=4.0)
    label = "I Understand, Continue"
    glyph_w = c.measure(theme.ICON["SHIELD"], "icon", 15.0)
    block_w = glyph_w + 10.0 + c.measure(label, "bold", 15.0)
    c.icon_label(((sh.x() + sh.right()) / 2.0 - block_w / 2.0, y + bh / 2.0),
                 "SHIELD", label, 15.0, 15.0, p.txt_on_accent,
                 label_kind="bold", gap=10.0)


def _page(c: Canvas, p: Palette, *, running: bool, cells=None,
          pct: float = 0.0) -> w.Shell:
    # A running test greys out every other nav row -- see sector_read._page.
    sh = shell(c, p, "sector-write", locked="sector-write" if running else None)
    w.page_header(c, p, sh, "Sector Write Test",
                  "Read + write test — destroys all data on disk")
    drive_picker(c, p, sh, DISK2)
    drive_info_card(c, p, sh, DISK2)

    btn = (sh.x(), sh.cursor, sh.right(), sh.cursor + 48.0)
    w.primary_button(c, p, btn, "Stop Test" if running else "Start Test",
                     danger=running)
    sh.cursor = btn[3] + theme.SECTION_GAP

    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + 372.0)
    w.card(c, p, box)
    w.tabs(c, p, (box[0], box[1], box[2], box[1] + 38.0),
           ["Sector Map", "Performance Chart"], 0)
    inner = (box[0] + theme.SECTOR_MAP_PAD, box[1] + 38.0 + theme.SECTOR_MAP_PAD,
             box[2] - theme.SECTOR_MAP_PAD, box[3] - theme.SECTOR_MAP_PAD)
    bottom = heat_grid(c, inner, cells or [], RAMP,
                       cols=theme.SECTOR_GRID_COLS, total=theme.TOTAL_UI_BLOCKS,
                       gap=theme.SECTOR_CELL_GAP)
    # The write test's legend differs from the read test's in two words, and the
    # difference is the point: a MISMATCH means the sector took the write and
    # read back wrong, which is worse than a sector that would not read.
    heat_legend(c, (inner[0], bottom + 22.0), RAMP,
                ["Not tested", "Good (heat)",
                 f"Slow (≥{theme.SLOW_THRESHOLD_MS:.0f} ms)", "Bad / mismatch"],
                p.txt_sec)
    sh.cursor = box[3] + theme.SECTION_GAP

    if running:
        w.progress_card(c, p, sh, pct, [
            ("Average speed", "121.4 MB/s"),
            ("Bad sectors", "6"),
            ("Slow blocks", "31"),
        ])
    return sh


def page(c: Canvas, p: Palette):
    _page(c, p, running=False)


def running(c: Canvas, p: Palette):
    _page(c, p, running=True, cells=_blocks(), pct=64.0)


def confirm(c: Canvas, p: Palette):
    """The named confirmation. Naming the disk IS the safety feature."""
    _page(c, p, running=False)
    win = (0.0, 0.0, theme.WINDOW_W, theme.WINDOW_H)
    cm.backdrop(c, win, black_alpha(140), radius=0.0)

    _, body = cm.frame(c, win, 420.0, 196.0, p.bg_sec, radius=10.0, margin=20.0)
    x0, y0, x1, _ = body

    c.text((x0, y0 + 8.0), "Destroy all data on this drive?", "bold", 15.0,
           p.txt_pri, anchor="lm")
    c.text((x0, y0 + 36.0), "This test will overwrite every sector on:",
           "regular", 13.0, p.txt_pri, anchor="lm")
    c.text((x0, y0 + 68.0),
           "Disk 2 — Corvid Pocket 32GB (29 GB, USB Flash)",
           "regular", 13.0, p.txt_pri, anchor="lm")
    c.text((x0, y0 + 100.0),
           "All data will be permanently lost. This cannot be undone.",
           "regular", 13.0, p.txt_pri, anchor="lm")

    bw, bh = 92.0, 30.0
    by = y0 + 128.0
    c.rect((x1 - bw * 2 - 10.0, by, x1 - bw - 10.0, by + bh), fill=p.bg_pri,
           radius=4.0, outline=p.accent, width=2.0)
    c.text((x1 - bw * 1.5 - 10.0, by + bh / 2.0), "Cancel", "regular", 13.0,
           p.txt_pri, anchor="mm")
    # The destructive button is danger red, and is the only red on screen.
    c.rect((x1 - bw, by, x1, by + bh), fill=p.danger, radius=4.0)
    c.text((x1 - bw / 2.0, by + bh / 2.0), "Continue", "regular", 13.0,
           theme.WHITE, anchor="mm")


SCENES = {
    "sector-write-gate": gate,
    "sector-write-page": page,
    "sector-write-running": running,
    "sector-write-confirm": confirm,
}
