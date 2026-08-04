"""Sector Read Test scenes."""

from __future__ import annotations

import theme
import widgets as w
from core.canvas import Canvas
from core.charts import ChartStyle, HeatRamp, heat_grid, heat_legend, line_chart
from core.colors import with_alpha
from theme import Palette

from scenes.shared import DISK0, drive_info_card, drive_picker, shell

RAMP = HeatRamp.diskoria()

# The invented scan: two thirds done, with a bad region at 42-47% of the disk.
#
# These two functions TRANSCRIBE demo.rs `block_latencies` / `chart_samples`, so
# a reference capture taken with --demo-heatmap shows the same scan these
# mockups draw. That duplication is deliberate (the mockups must not need the
# app to run) but it can drift: if demo.rs changes, change these to match, and
# re-capture to confirm. The visible symptom of drift is a heat map whose shape
# no longer matches the capture -- compare the two before trusting either.
SCANNED = 0.64
ROUGH = (0.42, 0.468)
TOTAL_GB = 931.5


def _blocks(total: int = theme.TOTAL_UI_BLOCKS):
    """Deterministic latencies -- a hash, not an RNG, so output never drifts."""
    out = []
    for i in range(int(total * SCANNED)):
        pos = i / total
        n = ((i * 6364136223846793005) % (1 << 64))
        n = ((n << 17) | (n >> 47)) % (1 << 64)
        jit = (n % 1000) / 1000.0
        if ROUGH[0] <= pos < ROUGH[1]:
            out.append(None if n % 11 == 0 else 180.0 + jit * 420.0)
        elif n % 149 == 0:
            out.append(230.0 + jit * 60.0)
        else:
            out.append(6.0 + pos * 9.0 + jit * 4.0)
    return out


def _chart_points():
    pts = []
    for i in range(int(240 * SCANNED)):
        frac = i / 240.0
        n = ((i * 2862933555777941757) % (1 << 64))
        n = ((n << 23) | (n >> 41)) % (1 << 64)
        jit = (n % 1000) / 1000.0
        base = 182.0 - frac * 74.0 + (jit - 0.5) * 7.0
        speed = base * 0.18 if ROUGH[0] <= frac < ROUGH[1] else base
        pts.append([frac * TOTAL_GB, max(1.0, speed)])
    return pts


def _viz_card(c: Canvas, p: Palette, sh: w.Shell, tab: int, cells=None):
    """The tabbed Sector Map / Performance Chart card."""
    h = 372.0
    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + h)
    w.card(c, p, box)
    w.tabs(c, p, (box[0], box[1], box[2], box[1] + 38.0),
           ["Sector Map", "Performance Chart"], tab)

    inner = (box[0] + theme.SECTOR_MAP_PAD, box[1] + 38.0 + theme.SECTOR_MAP_PAD,
             box[2] - theme.SECTOR_MAP_PAD, box[3] - theme.SECTOR_MAP_PAD)
    if tab == 0:
        bottom = heat_grid(c, inner, cells or [], RAMP,
                           cols=theme.SECTOR_GRID_COLS,
                           total=theme.TOTAL_UI_BLOCKS,
                           gap=theme.SECTOR_CELL_GAP)
        heat_legend(c, (inner[0], bottom + 22.0), RAMP,
                    ["Not scanned", "Good (heat)",
                     f"Slow (≥{theme.SLOW_THRESHOLD_MS:.0f} ms)",
                     "Bad / error"],
                    p.txt_sec)
    else:
        st = ChartStyle(bg=p.bg_pri, grid=with_alpha(p.border, 70),
                        axis=p.border, text=p.txt_sec, line=p.accent)
        line_chart(c, inner, _chart_points(), st, x_max=TOTAL_GB, y_max=300.0,
                   x_label="Position (GB)", y_label="MB/s")
    sh.cursor = box[3] + theme.SECTION_GAP


def _page(c: Canvas, p: Palette, *, running: bool, tab: int = 0,
          cells=None, pct: float = 0.0) -> None:
    # A running test pins you to its page: every other nav row greys out
    # (app.rs paint_nav_row, `can_select`).
    sh = shell(c, p, "sector-read", locked="sector-read" if running else None)
    w.page_header(c, p, sh, "Sector Read Test",
                  "Read-only scan — checks every sector for errors")
    drive_picker(c, p, sh, DISK0)
    drive_info_card(c, p, sh, DISK0)

    btn = (sh.x(), sh.cursor, sh.right(), sh.cursor + 48.0)
    w.primary_button(c, p, btn, "Stop Test" if running else "Start Test",
                     danger=running)
    sh.cursor = btn[3] + theme.SECTION_GAP

    _viz_card(c, p, sh, tab, cells)
    if running:
        w.progress_card(c, p, sh, pct, [
            ("Average speed", "154.8 MB/s"),
            ("Bad sectors", "6"),
            ("Slow blocks", "31"),
        ])


def page(c: Canvas, p: Palette):
    _page(c, p, running=False)


def heatmap(c: Canvas, p: Palette):
    _page(c, p, running=True, tab=0, cells=_blocks(), pct=SCANNED * 100)


def chart(c: Canvas, p: Palette):
    _page(c, p, running=True, tab=1, cells=_blocks(), pct=SCANNED * 100)


def _overlay(c: Canvas, p: Palette, word: str, colour, hints) -> None:
    """test_result_overlay.rs -- the window dims and one huge word is stamped
    across it, with a dark faux-outline built from offset copies."""
    screen = (0.0, 0.0, theme.WINDOW_W, theme.WINDOW_H)
    c.rect(screen, fill=(0, 0, 0, 120))

    outline = (20, 20, 22, 255)
    # Scaled to ~85% of the window width, as the app does.
    ref = c.measure(word, "bold", 100.0)
    size = min(100.0 * (theme.WINDOW_W * 0.85 / ref), theme.WINDOW_H * 0.55)
    cx = theme.WINDOW_W / 2.0
    cy = theme.WINDOW_H / 2.0 - size * 0.15

    o = max(1.5, size * 0.03)
    offsets = [(-o, 0), (o, 0), (0, -o), (0, o), (-o, -o), (o, -o), (-o, o), (o, o)]
    for dx, dy in offsets:
        c.text((cx + dx, cy + dy), word, "bold", size, outline, anchor="mm")
    c.text((cx, cy), word, "bold", size, colour, anchor="mm")

    hint_size = min(28.0, max(14.0, size * 0.16))
    line_h = hint_size * 1.3
    first = cy + size * 0.5 + line_h
    for i, line in enumerate(hints):
        y = first + i * line_h
        for dx, dy in ((-1.5, 0), (1.5, 0), (0, -1.5), (0, 1.5)):
            c.text((cx + dx, y + dy), line, "bold", hint_size, outline,
                   anchor="mm")
        c.text((cx, y), line, "bold", hint_size, colour, anchor="mm")


def result_pass(c: Canvas, p: Palette):
    _page(c, p, running=False, cells=_blocks(), pct=100.0)
    _overlay(c, p, "PASS", p.success, ["Press any key to continue."])


def result_warn(c: Canvas, p: Palette):
    _page(c, p, running=False, cells=_blocks(), pct=100.0)
    _overlay(c, p, "WARN", p.warning,
             ["Slow blocks were found — see the Performance Chart tab.",
              "Press any key to continue."])


def result_fail(c: Canvas, p: Palette):
    """A FAIL is raised MID-scan, so the hint says the test is still running."""
    _page(c, p, running=True, cells=_blocks(), pct=SCANNED * 100)
    _overlay(c, p, "FAIL", p.danger,
             ["Press any key to continue.", "(Test has not been stopped.)"])


SCENES = {
    "sector-read-page": page,
    "sector-read-heatmap": heatmap,
    "sector-read-chart": chart,
    "sector-read-result-pass": result_pass,
    "sector-read-result-warn": result_warn,
    "sector-read-result-fail": result_fail,
}
