"""Line charts and heat grids.

Written for Diskoria's Sector Map and Performance Chart. Nothing in Simulacra
uses these, so they are NOT covered by that wiki's byte-comparison gate --
`core/test_core.py` stands in for it, and changes here stay unverified against
pixels until a Diskoria capture confirms them.

A note on the heat ramp: it is transcribed, not invented. The mapping from read
latency to colour IS the information the picture carries, so a prettier ramp
would be a lie. `HeatRamp.diskoria()` reproduces `sector_cell_color` in the
app's `app.rs` line for line, including the truncation to u8.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from core.canvas import Canvas
from core.colors import RGBA


# ------------------------------------------------------------------ heat grid


@dataclass(frozen=True)
class HeatRamp:
    """Latency -> colour, plus the fixed colours for the non-heat states.

    `good` is the ramp's fast end and `hot` its slow end; a block at or beyond
    `slow_threshold_ms` takes `slow` outright rather than the ramp's end, which
    is why the ramp and the threshold have to travel together.
    """

    pending: RGBA
    bad: RGBA
    slow: RGBA
    good: RGBA
    hot: RGBA
    slow_threshold_ms: float

    @staticmethod
    def diskoria() -> "HeatRamp":
        """app.rs `sector_cell_color`, surface_test::SLOW_THRESHOLD_MS."""
        return HeatRamp(
            pending=(60, 60, 60, 255),
            bad=(244, 67, 54, 255),
            slow=(255, 193, 7, 255),
            good=(76, 175, 80, 255),
            # The app writes the ramp as `76 - 61*f`, `175 - 125*f`, `80 - 62*f`,
            # so the slow end is exactly (15, 50, 18).
            hot=(15, 50, 18, 255),
            slow_threshold_ms=200.0,
        )

    def color(self, ms: float | None, lo: float, hi: float) -> RGBA:
        """Colour for one block. `ms is None` means the read failed.

        `lo`/`hi` are the run's own min/max, so the ramp is calibrated to the
        drive in front of you rather than to an absolute scale. When the run has
        not established a spread yet, everything reads as `good` -- the app does
        the same rather than showing a meaningless gradient.
        """
        if ms is None:
            return self.bad
        if ms >= self.slow_threshold_ms:
            return self.slow
        if lo >= hi:
            return self.good
        rng = max(hi - lo, 0.1)
        f = min(1.0, max(0.0, (ms - lo) / rng))
        # int(), not round(): the Rust casts with `as u8`, which truncates.
        return (
            int(self.good[0] + (self.hot[0] - self.good[0]) * f),
            int(self.good[1] + (self.hot[1] - self.good[1]) * f),
            int(self.good[2] + (self.hot[2] - self.good[2]) * f),
            255,
        )


def heat_grid(c: Canvas, box, cells: Sequence[float | None], ramp: HeatRamp, *,
              cols: int, total: int | None = None, gap: float = 1.0,
              radius: float = 0.0) -> float:
    """A grid of latency cells, filling left-to-right then top-to-bottom.

    `cells` holds the blocks read so far (a `None` entry is a failed read);
    `total` is how many the finished scan will have, so the unread remainder
    draws as `pending` and the grid does not resize as the scan progresses.
    Returns the grid's bottom y.
    """
    total = total if total is not None else len(cells)
    x0, y0, x1, _ = box
    rows = -(-total // cols)  # ceil
    cell_w = (x1 - x0 - gap * (cols - 1)) / cols
    cell_h = cell_w

    # Calibrate the ramp over the GOOD cells only. A slow or failed block takes
    # a fixed colour, so letting one into the min/max stretches the scale to its
    # latency and flattens every good block onto the ramp's fast end. The app
    # does the same: it only records a Heat cell below the slow threshold.
    #
    # Not cosmetic. With one 600 ms block in the calibration the whole map
    # renders a uniform bright green; a real capture of the same scan has 310
    # distinct shades.
    good = [v for v in cells if v is not None and v < ramp.slow_threshold_ms]
    lo = min(good, default=0.0)
    hi = max(good, default=0.0)

    for i in range(total):
        r, col = divmod(i, cols)
        cx = x0 + col * (cell_w + gap)
        cy = y0 + r * (cell_h + gap)
        fill = ramp.color(cells[i], lo, hi) if i < len(cells) else ramp.pending
        c.rect((cx, cy, cx + cell_w, cy + cell_h), fill=fill, radius=radius)
    return y0 + rows * (cell_h + gap) - gap


def heat_legend(c: Canvas, xy, ramp: HeatRamp, labels: Sequence[str],
                text: RGBA, *, size: float = 12.0, swatch: float = 11.0,
                gap: float = 6.0, item_gap: float = 18.0) -> float:
    """The key under a heat grid. `labels` names pending/good/slow/bad in order.

    Without this the grid is decoration: the reader has no way to learn that
    amber means slow rather than "some other kind of bad".
    """
    x, y = xy
    for name, fill in zip(labels, (ramp.pending, ramp.good, ramp.slow, ramp.bad)):
        c.rect((x, y - swatch / 2.0, x + swatch, y + swatch / 2.0), fill=fill,
               radius=2.0)
        x += swatch + gap
        c.text((x, y), name, "regular", size, text, anchor="lm")
        x += c.measure(name, "regular", size) + item_gap
    return x


# ------------------------------------------------------------------ line chart


@dataclass
class ChartStyle:
    bg: RGBA
    grid: RGBA
    axis: RGBA
    text: RGBA
    line: RGBA
    fill: RGBA | None = None      # area under the curve
    dot: RGBA | None = None       # raw-sample scatter
    pad_l: float = 46.0
    pad_r: float = 12.0
    pad_t: float = 12.0
    pad_b: float = 34.0
    label_size: float = 11.0
    line_w: float = 1.5
    dot_r: float = 1.0


def _nice_step(span: float, target: int) -> float:
    """A round gridline interval: 1, 2, 5 or 10 times a power of ten."""
    if span <= 0:
        return 1.0
    raw = span / max(1, target)
    mag = 10.0 ** int(_floor_log10(raw))
    for m in (1.0, 2.0, 5.0, 10.0):
        if raw <= m * mag:
            return m * mag
    return 10.0 * mag


def _floor_log10(v: float) -> float:
    import math
    return math.floor(math.log10(v)) if v > 0 else 0.0


def line_chart(c: Canvas, box, points: Sequence[Sequence[float]], st: ChartStyle,
               *, x_max: float | None = None, y_max: float | None = None,
               x_label: str = "", y_label: str = "",
               raw: Sequence[Sequence[float]] | None = None,
               x_ticks: int = 8, y_ticks: int = 4) -> None:
    """A plot of (x, y) points with gridlines and axis labels.

    `x_max` fixes the axis to the whole span even when the run has only covered
    part of it -- an in-progress scan should show how far it has to go, which an
    auto-scaled axis hides.
    """
    x0, y0, x1, y1 = box
    c.rect(box, fill=st.bg)

    px0, py0 = x0 + st.pad_l, y0 + st.pad_t
    px1, py1 = x1 - st.pad_r, y1 - st.pad_b
    if px1 <= px0 or py1 <= py0:
        return

    xs = [p[0] for p in points] or [0.0]
    ys = [p[1] for p in points] or [0.0]
    xmax = x_max if x_max is not None else max(xs)
    ymax = y_max if y_max is not None else max(ys)
    xmax = xmax if xmax > 0 else 1.0
    ymax = ymax if ymax > 0 else 1.0

    def sx(v: float) -> float:
        return px0 + (px1 - px0) * min(1.0, max(0.0, v / xmax))

    def sy(v: float) -> float:
        return py1 - (py1 - py0) * min(1.0, max(0.0, v / ymax))

    # gridlines + tick labels
    ystep = _nice_step(ymax, y_ticks)
    v = 0.0
    while v <= ymax + 1e-9:
        gy = sy(v)
        c.line((px0, gy), (px1, gy), st.grid, 1.0)
        c.text((px0 - 6.0, gy), f"{v:g}", "regular", st.label_size, st.text,
               anchor="rm")
        v += ystep
    xstep = _nice_step(xmax, x_ticks)
    v = 0.0
    while v <= xmax + 1e-9:
        gx = sx(v)
        c.line((gx, py0), (gx, py1), st.grid, 1.0)
        c.text((gx, py1 + 6.0), f"{v:g}", "regular", st.label_size, st.text,
               anchor="ma")
        v += xstep

    c.line((px0, py0), (px0, py1), st.axis, 1.0)
    c.line((px0, py1), (px1, py1), st.axis, 1.0)

    if st.fill and len(points) > 1:
        poly = [(c.s(sx(p[0])), c.s(sy(p[1]))) for p in points]
        poly += [(c.s(sx(points[-1][0])), c.s(py1)), (c.s(px0), c.s(py1))]
        c.d.polygon(poly, fill=st.fill)

    if st.dot and raw:
        for p in raw:
            c.circle((sx(p[0]), sy(p[1])), st.dot_r, fill=st.dot)

    for a, b in zip(points, points[1:]):
        c.line((sx(a[0]), sy(a[1])), (sx(b[0]), sy(b[1])), st.line, st.line_w)

    if x_label:
        c.text(((px0 + px1) / 2.0, y1 - 4.0), x_label, "regular",
               st.label_size, st.text, anchor="md")
    if y_label:
        c.text((x0 + 10.0, (py0 + py1) / 2.0), y_label, "regular",
               st.label_size, st.text, anchor="mm")
