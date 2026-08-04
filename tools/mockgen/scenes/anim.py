"""Animations.

Pillow encodes GIFs directly -- no ffmpeg on this machine. A scenes module
exposes ANIMATIONS = {name: fn} returning [(Canvas, duration_ms)].

Rendered at scale 1 and quantised to 128 colours by core/render.py, which keeps
a full-window animation near 1 MB.

The sector scan is the one thing in this app that is far better animated than
described: the heat map filling, and the bad region appearing part-way through,
is the whole story of what the page does.
"""

from __future__ import annotations

import theme
import widgets as w
from core.canvas import Canvas
from core.charts import HeatRamp, heat_grid, heat_legend
from theme import Palette

from scenes.shared import DISK0, drive_info_card, drive_picker, shell
from scenes.sector_read import _blocks

RAMP = HeatRamp.diskoria()

# Frames, and how far through the scan each one is. Weighted so the frames
# around the damaged region (0.42-0.47) are closer together -- that is the part
# worth watching, and an even spacing skips past it.
STOPS = [0.0, 0.06, 0.14, 0.22, 0.30, 0.38,
         0.43, 0.45, 0.47, 0.50, 0.56, 0.64, 0.74, 0.86, 1.0]


def _frame(p: Palette, frac: float) -> Canvas:
    c = Canvas(theme.WINDOW_W, theme.WINDOW_H, scale=1)
    running = 0.0 < frac < 1.0
    # A running test greys out every other nav row -- see sector_read._page.
    sh = shell(c, p, "sector-read", locked="sector-read" if running else None)
    w.page_header(c, p, sh, "Sector Read Test",
                  "Read-only scan — checks every sector for errors")
    drive_picker(c, p, sh, DISK0)
    drive_info_card(c, p, sh, DISK0)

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

    # All blocks the scan would have read by this point. Sliced from the same
    # deterministic series the stills use, so the animation and the screenshots
    # show one scan rather than two similar ones.
    full = _blocks()
    n = int(len(full) / 0.64 * frac)
    cells = full[:min(n, len(full))]

    bottom = heat_grid(c, inner, cells, RAMP, cols=theme.SECTOR_GRID_COLS,
                       total=theme.TOTAL_UI_BLOCKS, gap=theme.SECTOR_CELL_GAP)
    heat_legend(c, (inner[0], bottom + 22.0), RAMP,
                ["Not scanned", "Good (heat)",
                 f"Slow (≥{theme.SLOW_THRESHOLD_MS:.0f} ms)", "Bad / error"],
                p.txt_sec)
    sh.cursor = box[3] + theme.SECTION_GAP

    bad = sum(1 for v in cells if v is None)
    slow = sum(1 for v in cells if v is not None and v >= theme.SLOW_THRESHOLD_MS)
    w.progress_card(c, p, sh, frac * 100.0, [
        ("Average speed", "154.8 MB/s"),
        ("Bad sectors", str(bad)),
        ("Slow blocks", str(slow)),
    ])
    return c


def sector_scan(p: Palette):
    frames = [(_frame(p, f), 420) for f in STOPS]
    # Hold the last frame, so the finished map is readable before it loops.
    frames[-1] = (frames[-1][0], 2200)
    return frames


ANIMATIONS = {"sector-read-scan": sector_scan}
