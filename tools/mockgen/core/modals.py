"""The parts of a blocking overlay that are not app-specific.

A modal's *content* belongs to its app; its scaffolding does not. What is here:
the dimming backdrop, centring a frame, hazard tape, and a barber-pole progress
bar. Everything takes its colours and metrics as arguments.

Two things worth carrying to a new app, both learned by getting them wrong:

  - Backdrop alpha is MEASURED, never taken from the source. Simulacra's source
    says 160; the blend that actually lands on screen is ~98. Pass what a pixel
    scan says, not what the Rust says.
  - Hazard stripes lean so each bar's BOTTOM sits right of its top. Getting this
    backwards was wrong in three places at once, because all three came from one
    helper. `Canvas.stripes` owns the lean; do not re-implement it.
"""

from __future__ import annotations

from core.canvas import Canvas
from core.colors import RGBA, WHITE, black_alpha


def backdrop(c: Canvas, box, fill: RGBA, radius: float = 8.0) -> None:
    """Dim the window behind a modal."""
    c.rect(box, fill=fill, radius=radius)


def centre(box, w: float, h: float) -> tuple[float, float, float, float]:
    """Centre a `w` x `h` rect inside `box`. Pure arithmetic, draws nothing."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    mx0, my0 = cx - w / 2.0, cy - h / 2.0
    return (mx0, my0, mx0 + w, my0 + h)


def frame(c: Canvas, box, w: float, h: float, fill: RGBA, *,
          radius: float = 10.0, margin: float = 22.0):
    """Draw a centred modal panel; return (outer_box, content_box)."""
    outer = centre(box, w, h)
    c.rect(outer, fill=fill, radius=radius)
    content = (outer[0] + margin, outer[1] + margin,
               outer[2] - margin, outer[3] - margin)
    return outer, content


def hazard_tape(c: Canvas, box, yellow: RGBA, black: RGBA, *,
                stripe_w: float | None = None, sheen_alpha: int = 45) -> None:
    """One band of hazard tape.

    `stripe_w` defaults to the band's own height, which makes the period twice
    the height and the bars a true 45 degrees. The sheen is MEASURED at ~45
    alpha; sources that state 80 do not describe what lands on screen.
    """
    x0, y0, x1, y1 = box
    w = stripe_w if stripe_w is not None else (y1 - y0)
    c.stripes(box, yellow, black, w)
    if sheen_alpha > 0:
        lay = Canvas(c.w, c.h, c.scale)
        lay.sheen(box, sheen_alpha)
        c.paste_clipped(lay.img, box)


def progress_bar(c: Canvas, box, fraction: float, *, track: RGBA, fill: RGBA,
                 stripe: RGBA, readout: str = "", radius: float = 6.0,
                 stripe_w: float = 13.0, phase: float = 0.0,
                 text_fill: RGBA = WHITE, halo: RGBA | None = None,
                 text_size: float = 13.0) -> None:
    """Track plus a barber-pole fill, then the readout stamped over the middle.

    `phase` offsets the bands so an animation can march them; it is the caller's
    frame counter, not a clock, so output stays deterministic.
    """
    x0, y0, x1, y1 = box
    c.rect(box, fill=track, radius=radius)

    fill_w = (x1 - x0) * max(0.0, min(1.0, fraction))
    if fill_w > 1:
        lay = Canvas(c.w, c.h, c.scale)
        lay.rect((x0, y0, x0 + fill_w, y1), fill=fill)
        h = y1 - y0
        x = x0 - h - stripe_w * 4 + (phase % (stripe_w * 2))
        while x < x0 + fill_w + h:
            lay.d.polygon(
                [(lay.s(x), lay.s(y1)),
                 (lay.s(x + stripe_w), lay.s(y1)),
                 (lay.s(x + stripe_w + h), lay.s(y0)),
                 (lay.s(x + h), lay.s(y0))],
                fill=stripe,
            )
            x += stripe_w * 2
        c.paste_clipped(lay.img, (x0, y0, x0 + fill_w, y1), radius)

    if readout:
        c.text_halo(((x0 + x1) / 2.0, (y0 + y1) / 2.0), readout, "bold",
                    text_size, text_fill, halo or black_alpha(160), anchor="mm",
                    offsets=((-1, -1), (1, -1), (-1, 1), (1, 1)))
