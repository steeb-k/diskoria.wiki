"""Tray icons and the flyout.

The icons are TRANSCRIBED from `tray.rs`, not approximated: `render_thermometer_icon`
and `render_alert_icon` are deterministic pixel loops, so the drawing below is
the same arithmetic at a larger scale. Drawing them big is deliberate -- at their
real 32x32 they are illegible in a wiki, and a photograph of a taskbar would be
worse.

The flyout is a real 280x168 undecorated always-on-top window (flyout.rs:47).
Its contents are drawn here from the same source.
"""

from __future__ import annotations

import theme
import widgets as w
from core.canvas import Canvas
from theme import Palette

# tray.rs:32-40 `temp_color`.
def temp_color(temp_c: int | None):
    if temp_c is None:
        return (128, 128, 128, 255)      # no reading
    if temp_c < 45:
        return (39, 174, 96, 255)        # #27AE60 green
    if temp_c < 60:
        return (241, 196, 15, 255)       # #F1C40F yellow
    if temp_c < 70:
        return (230, 126, 34, 255)       # #E67E22 orange
    return (231, 76, 60, 255)            # #E74C3C red


# tray.rs:88-99 -- geometry in the 32x32 icon grid.
ICON_SIZE = 32
BULB_C = (16, 25)
BULB_R = 5
STEM_X = (14, 18)
STEM_Y = (6, 22)
# tray.rs:107 -- the stem outline, deliberately light so it shows on dark taskbars.
STEM_RGB = (220, 220, 220)
STEM_ALPHA = 200


def thermometer(c: Canvas, origin, scale: float, temp_c: int | None) -> None:
    """`render_thermometer_icon`, pixel for pixel, at `scale` times its size."""
    r, g, b, _ = temp_color(temp_c)
    ox, oy = origin

    # tray.rs:101-105 -- no reading draws a half-full stem rather than an empty
    # one, so "unknown" cannot be mistaken for "stone cold".
    frac = 0.5 if temp_c is None else min(100, max(0, temp_c)) / 100.0
    stem_h = STEM_Y[1] - STEM_Y[0]
    fill_top = STEM_Y[1] - int(frac * stem_h)

    for py in range(ICON_SIZE):
        for px in range(ICON_SIZE):
            dx, dy = px - BULB_C[0], py - BULB_C[1]
            in_bulb = dx * dx + dy * dy <= BULB_R * BULB_R
            in_stem = (STEM_X[0] <= px <= STEM_X[1]
                       and STEM_Y[0] <= py <= STEM_Y[1])
            in_fill = (in_stem and STEM_X[0] < px < STEM_X[1]
                       and fill_top <= py <= STEM_Y[1])

            if in_bulb or in_fill:
                fill = (r, g, b, 255)
            elif in_stem:
                fill = (*STEM_RGB, STEM_ALPHA)
            else:
                continue
            x0 = ox + px * scale
            y0 = oy + py * scale
            c.rect((x0, y0, x0 + scale, y0 + scale), fill=fill)


def alert_icon(c: Canvas, origin, scale: float, critical: bool) -> None:
    """`render_alert_icon` -- a solid block with an exclamation mark.

    tray.rs:54 notes white is hard to read on the bright yellow, so a warning
    uses black. Same reasoning as the app's txt_on_accent rule.
    """
    bg = (231, 76, 60, 255) if critical else (241, 196, 15, 255)
    fg = theme.WHITE if critical else theme.BLACK
    ox, oy = origin
    side = ICON_SIZE * scale
    c.rect((ox, oy, ox + side, oy + side), fill=bg, radius=scale * 2)
    c.text((ox + side / 2.0, oy + side / 2.0), "!", "bold", side * 0.72, fg,
           anchor="mm")


def tray_icons(c: Canvas, p: Palette):
    """One strip: the thermometer at each band, then the two alert states."""
    c.rect((0.0, 0.0, theme.WINDOW_W, 300.0), fill=p.bg_sec)

    scale = 4.0
    side = ICON_SIZE * scale
    samples = [
        (38, "38 degC", "Green"),
        (52, "52 degC", "Yellow"),
        (64, "64 degC", "Orange"),
        (74, "74 degC", "Red"),
        (None, "no reading", "Grey"),
    ]
    # Measure the WHOLE strip -- five thermometers, the separator, and both
    # alert icons -- and centre that. Centring only the thermometers pushed the
    # critical icon off the right edge.
    gap = 44.0
    sep = 74.0
    total = (len(samples) + 2) * side + (len(samples) + 1) * gap + sep
    x = (theme.WINDOW_W - total) / 2.0
    top = 70.0

    for temp, label, band in samples:
        # A tile behind each icon, so the light stem outline is visible the way
        # it would be against a taskbar rather than floating on the page.
        c.rect((x - 12.0, top - 12.0, x + side + 12.0, top + side + 12.0),
               fill=p.bg_pri, radius=8.0)
        thermometer(c, (x, top), scale, temp)
        c.text((x + side / 2.0, top + side + 34.0), label, "bold", 14.0,
               p.txt_pri, anchor="mm")
        c.text((x + side / 2.0, top + side + 54.0), band, "regular", 12.0,
               p.txt_sec, anchor="mm")
        x += side + gap

    # The two alert states, set apart -- they REPLACE the thermometer rather
    # than modifying it, and the gap says so.
    x += sep - gap
    c.line((x - sep / 2.0, top - 6.0), (x - sep / 2.0, top + side + 6.0),
           p.border, 1.0)
    for critical, label in ((False, "Warning"), (True, "Critical")):
        c.rect((x - 12.0, top - 12.0, x + side + 12.0, top + side + 12.0),
               fill=p.bg_pri, radius=8.0)
        alert_icon(c, (x, top), scale, critical)
        c.text((x + side / 2.0, top + side + 34.0), label, "bold", 14.0,
               p.txt_pri, anchor="mm")
        c.text((x + side / 2.0, top + side + 54.0), "alert", "regular", 12.0,
               p.txt_sec, anchor="mm")
        x += side + gap

    return (0.0, 0.0, theme.WINDOW_W, 268.0)


# ------------------------------------------------------------------- flyout

FLYOUT_W, FLYOUT_H = 280.0, 168.0


def flyout(c: Canvas, p: Palette):
    """flyout.rs -- the hover panel. 280x168, undecorated, always on top."""
    pad = 40.0
    c.rect((0.0, 0.0, FLYOUT_W + pad * 2, FLYOUT_H + pad * 2), fill=p.bg_sec)
    x0, y0 = pad, pad
    x1, y1 = x0 + FLYOUT_W, y0 + FLYOUT_H
    c.rect((x0, y0, x1, y1), fill=p.bg_pri, radius=8.0, outline=p.border,
           width=1.0)

    c.text((x0 + 16.0, y0 + 26.0), "Meridian ST2000-CX", "bold", 14.0,
           p.txt_pri, anchor="lm")

    # The temperature, in the same band colour the tray icon uses.
    c.text((x0 + 16.0, y0 + 68.0), "58°C", "bold", 34.0,
           temp_color(58), anchor="lm")
    thermometer(c, (x1 - 78.0, y0 + 34.0), 2.0, 58)

    c.text((x0 + 16.0, y0 + 106.0), "Wear: 42%", "regular", 13.0, p.txt_sec,
           anchor="lm")
    c.text((x0 + 16.0, y0 + 132.0), "Updated 2m ago", "regular", 12.0,
           p.weak_text, anchor="lm")

    return (0.0, 0.0, FLYOUT_W + pad * 2, FLYOUT_H + pad * 2)


SCENES = {
    "tray-icons": tray_icons,
    "tray-flyout": flyout,
}
