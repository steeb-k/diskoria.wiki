"""Benchmark scenes.

The only page that picks a VOLUME rather than a physical disk, because it works
by writing a temporary file -- which is also why it needs somewhere to write.
"""

from __future__ import annotations

from dataclasses import replace

import theme
import widgets as w
from core.canvas import Canvas
from theme import Palette

from scenes.shared import DISK0, drive_picker, shell

# speed.rs paint_speed_metric_cell -- title, value + unit, footnote, each
# centred. The footnote names the block size the figure was measured at, which
# is why the two random rows read 4 KiB and the sequential ones 1 MiB.
TILES = [
    ("SEQUENTIAL READ", "3412.7", "1 MiB blocks"),
    ("SEQUENTIAL WRITE", "2988.1", "1 MiB blocks"),
    ("RANDOM 4K READ", "74.6", "4 KiB blocks"),
    ("RANDOM 4K WRITE", "191.2", "4 KiB blocks"),
]

# The Benchmark page picks a VOLUME, not a disk: one combo, whose first row is
# the mount point and model and whose neutral chip is the volume's free space
# (the per-partition equivalent of the drive's size chip). There is no second
# row -- a disk with no mounted volume is listed here unselectable instead
# (KI-15), rather than the page repointing the shared drive selection.
VOLUME = replace(
    DISK0,
    title_override="C:\\ — Aurora NX-1000 1TB",
    chips=[("412 GB free", "size"), ("SSD", "media"), ("NVMe", "bus")],
)

TILE_H = 120.0
TILE_GAP = 12.0
TILE_PAD = 12.0


def _tiles(c: Canvas, p: Palette, sh: w.Shell, done: int) -> None:
    """The four results, two to a row. Unmeasured tiles read as a dash: the app
    fills them one at a time, in order, not all at once.

    The value is MONOSPACE (FontFamily::Monospace, i.e. egui's own Hack) at 28
    with a 13px "MB/s" beside it, the pair centred in the tile between the
    title and the footnote. Proportional digits would let the four figures
    wander as they land, which is the reason the app picked mono.
    """
    tw = (sh.width() - TILE_GAP) / 2.0
    for i, (title, value, foot) in enumerate(TILES):
        col, row = i % 2, i // 2
        x0 = sh.x() + col * (tw + TILE_GAP)
        y0 = sh.cursor + row * (TILE_H + TILE_GAP)
        box = (x0, y0, x0 + tw, y0 + TILE_H)
        cx = (box[0] + box[2]) / 2.0
        w.card(c, p, box)
        c.rect(box, outline=p.border, width=theme.CARD_BORDER_W,
               radius=theme.CARD_RADIUS)

        c.text((cx, y0 + TILE_PAD), title, "regular", 10.0, p.txt_sec,
               anchor="ma")
        c.text((cx, y0 + TILE_H - TILE_PAD), foot, "regular", 11.0, p.txt_sec,
               anchor="md")

        # Centred between the title's bottom and the footnote's top, as the app
        # computes it -- not on the tile's own centre line.
        mid = (y0 + TILE_PAD + 13.0 + (y0 + TILE_H - TILE_PAD - 15.0)) / 2.0
        shown = value if i < done else "—"
        kind = "mono" if i < done else "regular"
        vw = c.measure(shown, kind, 28.0 if i < done else 20.0)
        uw = c.measure("MB/s", "regular", 13.0)
        vx = cx - (vw + 8.0 + uw) / 2.0
        c.text((vx, mid), shown, kind, 28.0 if i < done else 20.0,
               p.txt_pri if i < done else p.txt_sec, anchor="lm")
        c.text((vx + vw + 8.0, mid), "MB/s", "regular", 13.0, p.txt_sec,
               anchor="lm")
    sh.cursor += 2 * TILE_H + TILE_GAP


def _page(c: Canvas, p: Palette, *, running: bool, done: int,
          pct: float, op: str, mbps: str = "0.0 MB/s") -> None:
    # A running test greys out every other nav row -- see sector_read._page.
    sh = shell(c, p, "benchmark", locked="benchmark" if running else None)
    w.page_header(c, p, sh, "Benchmark",
                  "Measure sequential and random read/write performance")
    drive_picker(c, p, sh, VOLUME, disabled=running)

    btn = (sh.x(), sh.cursor, sh.right(), sh.cursor + 48.0)
    w.primary_button(c, p, btn, "Stop Test" if running else "Start Test",
                     danger=running)
    sh.cursor = btn[3] + theme.SECTION_GAP

    if running or done:
        # The progress card stacks its lines: label, bar, percentage, then the
        # operation and its live throughput -- one under the other, all left
        # aligned, because it is an egui vertical layout inside a Frame.
        box = (sh.x(), sh.cursor, sh.right(), sh.cursor + 142.0)
        w.card(c, p, box)
        c.rect(box, outline=p.border, width=theme.CARD_BORDER_W,
               radius=theme.CARD_RADIUS)
        left = sh.x() + theme.CARD_PAD_X
        right = sh.right() - theme.CARD_PAD_X
        c.text((left, box[1] + 20.0), "PROGRESS", "regular", 11.0, p.txt_sec,
               anchor="lm")
        bar = (left, box[1] + 37.0, right, box[1] + 55.0)
        c.rect(bar, fill=p.bg_sec, radius=4.0)
        bw = (bar[2] - bar[0]) * pct / 100.0
        if bw > 2:
            c.rect((bar[0], bar[1], bar[0] + bw, bar[3]), fill=p.accent,
                   radius=4.0)
        c.text((left, box[1] + 67.0), f"{pct:.1f}%", "regular", 14.0, p.txt_pri,
               anchor="lm")
        c.text((left, box[1] + 96.0), op, "regular", 14.0, p.txt_pri,
               anchor="lm")
        c.text((left, box[1] + 118.0), mbps, "regular", 13.0, p.txt_sec,
               anchor="lm")
        sh.cursor = box[3] + theme.SECTION_GAP

    _tiles(c, p, sh, done)


def page(c: Canvas, p: Palette):
    _page(c, p, running=False, done=0, pct=0.0, op="Ready")


def progress(c: Canvas, p: Palette):
    _page(c, p, running=True, done=2, pct=62.0, op="Random 4K read",
          mbps="71.3 MB/s")


def complete(c: Canvas, p: Palette):
    _page(c, p, running=False, done=4, pct=100.0, op="Complete")


SCENES = {
    "benchmark-page": page,
    "benchmark-progress": progress,
    "benchmark-complete": complete,
}
