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

GATE_LINES = [
    "This test will write data to every sector on the selected drive",
    "and immediately read it back to verify the write.",
    "",
    "ALL EXISTING DATA ON THE DRIVE WILL BE PERMANENTLY DESTROYED.",
    "This operation cannot be undone.",
    "",
    "Do not select a drive that contains any data you wish to keep.",
    "Only proceed if you intend to wipe this device completely.",
]


def gate(c: Canvas, p: Palette):
    """The blocker page. Shown every run -- the acknowledgement is never saved."""
    sh = shell(c, p, "sector-write")
    w.page_header(c, p, sh, "Sector Write Test",
                  "Read + write test — destroys all data on disk")

    y = sh.cursor + 10.0
    c.text((sh.x(), y), theme.ICON["WARNING"], "icon", 34.0, p.warning,
           anchor="la")
    y += 54.0
    for line in GATE_LINES:
        if line:
            bold = line.startswith("ALL EXISTING")
            c.text((sh.x(), y), line, "bold" if bold else "regular", 14.0,
                   p.danger if bold else p.txt_pri, anchor="la")
        y += 22.0

    y += 18.0
    bw, bh = 262.0, 44.0
    c.rect((sh.x(), y, sh.x() + bw, y + bh), fill=p.bg_pri, radius=6.0,
           outline=p.border, width=1.0)
    c.icon_label((sh.x() + 20.0, y + bh / 2.0), "SHIELD",
                 "I Understand, Continue", 15.0, 14.0, p.txt_pri, gap=10.0)


def _page(c: Canvas, p: Palette, *, running: bool, cells=None,
          pct: float = 0.0) -> w.Shell:
    sh = shell(c, p, "sector-write")
    w.page_header(c, p, sh, "Sector Write Test",
                  "Read + write test — destroys all data on disk")
    drive_picker(c, p, sh, DISK2)
    drive_info_card(c, p, sh, DISK2)

    btn = (sh.x(), sh.cursor, sh.right(), sh.cursor + 46.0)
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
