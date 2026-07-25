"""Benchmark scenes.

The only page that picks a VOLUME rather than a physical disk, because it works
by writing a temporary file -- which is also why it needs somewhere to write.
"""

from __future__ import annotations

import theme
import widgets as w
from core.canvas import Canvas
from theme import Palette

from scenes.shared import DISK0, drive_picker, shell

TILES = [
    ("SEQUENTIAL READ", "3412.7", "MB/s"),
    ("SEQUENTIAL WRITE", "2988.1", "MB/s"),
    ("RANDOM 4K READ", "74.6", "MB/s"),
    ("RANDOM 4K WRITE", "191.2", "MB/s"),
]


def _volume_row(c: Canvas, p: Palette, sh: w.Shell) -> None:
    """The volume picker sits under the drive picker -- this page needs a
    mounted volume, so a partition-less disk cannot be tested at all."""
    box = (sh.x() + 36.0, sh.cursor, sh.right(), sh.cursor + 40.0)
    c.rect(box, fill=p.bg_pri, radius=6.0)
    c.text((box[0] + 12.0, sh.cursor + 20.0),
           "C:\\  Workstation  —  NTFS,  412 GB free", "regular", 13.0,
           p.txt_pri, anchor="lm")
    ax, ay = box[2] - 20.0, sh.cursor + 20.0
    c.line((ax - 5.0, ay - 2.5), (ax, ay + 2.5), p.txt_sec, 1.5)
    c.line((ax, ay + 2.5), (ax + 5.0, ay - 2.5), p.txt_sec, 1.5)
    sh.cursor = box[3] + 16.0


def _tiles(c: Canvas, p: Palette, sh: w.Shell, done: int) -> None:
    """The four results, two to a row. Unmeasured tiles read as a dash: the app
    fills them one at a time, in order, not all at once."""
    tw = (sh.width() - 12.0) / 2.0
    th = 92.0
    for i, (title, value, unit) in enumerate(TILES):
        col, row = i % 2, i // 2
        x0 = sh.x() + col * (tw + 12.0)
        y0 = sh.cursor + row * (th + 12.0)
        box = (x0, y0, x0 + tw, y0 + th)
        w.card(c, p, box)
        c.rect(box, outline=p.border, width=1.0, radius=theme.CARD_RADIUS)
        c.text((x0 + 16.0, y0 + 20.0), title, "regular", 10.5, p.txt_sec,
               anchor="lm")
        if i < done:
            c.text((x0 + 16.0, y0 + 52.0), value, "bold", 27.0, p.txt_pri,
                   anchor="lm")
            vw = c.measure(value, "bold", 27.0)
            c.text((x0 + 22.0 + vw, y0 + 56.0), unit, "regular", 13.0,
                   p.txt_sec, anchor="lm")
        else:
            c.text((x0 + 16.0, y0 + 52.0), "—", "bold", 27.0, p.weak_text,
                   anchor="lm")
    sh.cursor += 2 * (th + 12.0)


def _page(c: Canvas, p: Palette, *, running: bool, done: int,
          pct: float, op: str) -> None:
    sh = shell(c, p, "benchmark")
    w.page_header(c, p, sh, "Benchmark",
                  "Measure sequential and random read/write performance")
    drive_picker(c, p, sh, DISK0)
    _volume_row(c, p, sh)

    btn = (sh.x(), sh.cursor, sh.right(), sh.cursor + 46.0)
    w.primary_button(c, p, btn, "Stop Test" if running else "Start Test",
                     danger=running)
    sh.cursor = btn[3] + theme.SECTION_GAP

    if running or done:
        box = (sh.x(), sh.cursor, sh.right(), sh.cursor + 76.0)
        w.card(c, p, box)
        left = sh.x() + theme.CARD_PAD_X
        c.text((left, sh.cursor + 20.0), "PROGRESS", "regular", 10.5, p.txt_sec,
               anchor="lm")
        c.text((sh.right() - theme.CARD_PAD_X, sh.cursor + 20.0), op,
               "regular", 12.0, p.txt_sec, anchor="rm")
        bar = (left, sh.cursor + 34.0, sh.right() - theme.CARD_PAD_X,
               sh.cursor + 48.0)
        c.rect(bar, fill=p.bg_sec, radius=7.0)
        bw = (bar[2] - bar[0]) * pct / 100.0
        if bw > 2:
            c.rect((bar[0], bar[1], bar[0] + bw, bar[3]), fill=p.accent,
                   radius=7.0)
        c.text((left, sh.cursor + 62.0), f"{pct:.1f}%", "bold", 14.0, p.txt_pri,
               anchor="lm")
        sh.cursor = box[3] + theme.SECTION_GAP

    c.text((sh.x(), sh.cursor), "Test Results", "regular", 13.0, p.txt_sec,
           anchor="la")
    sh.cursor += 22.0
    _tiles(c, p, sh, done)


def page(c: Canvas, p: Palette):
    _page(c, p, running=False, done=0, pct=0.0, op="Ready")


def progress(c: Canvas, p: Palette):
    _page(c, p, running=True, done=2, pct=62.0, op="Random 4K read")


def complete(c: Canvas, p: Palette):
    _page(c, p, running=False, done=4, pct=100.0, op="Complete")


SCENES = {
    "benchmark-page": page,
    "benchmark-progress": progress,
    "benchmark-complete": complete,
}
