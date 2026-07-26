"""Settings and About.

Both drawn against real reference captures. Two things the captures corrected:

  - Settings' section order is Theme, Accent, Monitoring, Test Results, Window,
    Updates. Each is a card with its heading INSIDE it, not a grey label above.
  - The three monitoring sliders are not all one colour: temperature-critical
    runs red while the other two take the accent, so severity reads at a glance.

Card spacing is theme.CARD_GAP, not a local constant: KI-18 replaced the app's
hand-computed card heights with card.rs::CardLayout and normalised the gaps, so
this page is the one most affected by that change.
"""

from __future__ import annotations

import theme
import widgets as w
from core import egui
from core.canvas import Canvas
from core.colors import with_alpha
from theme import Palette

from scenes.shared import shell


def _card(c: Canvas, p: Palette, sh: w.Shell, height: float, title: str):
    """A settings card: rounded panel, heading inside the top-left."""
    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + height)
    c.rect(box, fill=p.bg_pri, radius=theme.CARD_RADIUS, outline=p.border,
           width=1.0)
    c.text((box[0] + theme.CARD_PAD_X, box[1] + 22.0), title, "bold", 14.0,
           p.txt_pri, anchor="lm")
    sh.cursor = box[3] + theme.CARD_GAP
    return box


def _toggle(c: Canvas, p: Palette, right_x: float, y: float, on: bool) -> None:
    """The pill switch on the right of a row."""
    tw, th = 46.0, 24.0
    x0 = right_x - tw
    c.rect((x0, y - th / 2.0, right_x, y + th / 2.0),
           fill=p.accent if on else p.bg_sec, radius=th / 2.0)
    kx = right_x - th / 2.0 - 1.0 if on else x0 + th / 2.0 + 1.0
    c.circle((kx, y), th / 2.0 - 3.0, fill=theme.WHITE)


def _slider(c: Canvas, p: Palette, box, frac: float, fill) -> None:
    x0, y0, x1, y1 = box
    c.rect(box, fill=p.txt_sec, radius=(y1 - y0) / 2.0)
    c.rect((x0, y0, x0 + (x1 - x0) * frac, y1), fill=fill,
           radius=(y1 - y0) / 2.0)


def _pill_button(c: Canvas, p: Palette, box, label: str, fill, fg) -> None:
    c.rect(box, fill=fill, radius=5.0)
    c.text(((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0), label,
           "regular", 12.5, fg, anchor="mm")


def settings(c: Canvas, p: Palette):
    sh = shell(c, p, "settings")
    sh.cursor = sh.body[1] + 8.0

    # ── Theme ────────────────────────────────────────────────────────────────
    box = _card(c, p, sh, 92.0, "Theme")
    egui.segmented(c, p, (box[0] + 16.0, box[1] + 40.0, box[2] - 16.0,
                          box[1] + 74.0),
                   ["Auto", "Dark", "Light"], "Auto", radius=6.0,
                   thumb_radius=6.0, thumb_inset=0.0, size=13.0,
                   track=p.bg_sec, on_text=p.txt_on_accent, off_text=p.txt_pri)

    # ── Accent ───────────────────────────────────────────────────────────────
    box = _card(c, p, sh, 176.0, "Accent")
    egui.segmented(c, p, (box[0] + 16.0, box[1] + 40.0, box[2] - 16.0,
                          box[1] + 74.0),
                   ["Windows accent", "Palette"], "Palette", radius=6.0,
                   thumb_radius=6.0, thumb_inset=0.0, size=13.0,
                   track=p.bg_sec, on_text=p.txt_on_accent, off_text=p.txt_pri)
    sx = box[0] + 16.0
    for colour, _name in theme.ACCENT_PALETTE:
        c.rect((sx, box[1] + 86.0, sx + 28.0, box[1] + 114.0), fill=colour,
               radius=4.0)
        if colour == p.accent:
            c.rect((sx - 2.0, box[1] + 84.0, sx + 30.0, box[1] + 116.0),
                   outline=p.accent, width=2.0, radius=6.0)
        sx += 34.0
    c.text((box[0] + 16.0, box[1] + 128.0), "Custom hex (#RRGGBB)", "regular",
           12.0, p.txt_sec, anchor="lm")
    egui.text_field(c, p, (box[0] + 16.0, box[1] + 140.0, box[2] - 16.0,
                           box[1] + 166.0),
                    "#8E44AD", size=13.0, radius=4.0)

    # ── Monitoring ───────────────────────────────────────────────────────────
    box = _card(c, p, sh, 274.0, "Monitoring")
    left = box[0] + 16.0
    right = box[2] - 16.0
    c.text((left, box[1] + 62.0), "Enable background monitoring", "regular",
           13.0, p.txt_pri, anchor="lm")
    _toggle(c, p, right, box[1] + 62.0, True)

    c.text((left, box[1] + 96.0), "Poll interval", "regular", 12.5, p.txt_sec,
           anchor="lm")
    egui.segmented(c, p, (left + 130.0, box[1] + 82.0, right, box[1] + 110.0),
                   ["1 min", "3 min", "5 min", "10 min"], "3 min", radius=5.0,
                   thumb_radius=5.0, thumb_inset=0.0, size=12.0,
                   track=p.bg_sec, on_text=p.txt_on_accent, off_text=p.txt_pri)

    rows = [
        ("Temperature warning  (60°C)", 0.60, p.accent),
        ("Temperature critical  (70°C)", 0.70, theme.hexc("E7352B")),
        ("Wear level alert  (90%)", 0.80, p.accent),
    ]
    y = box[1] + 130.0
    for label, frac, fill in rows:
        c.text((left, y), label, "regular", 12.5, p.txt_pri, anchor="lm")
        _slider(c, p, (left + 240.0, y - 6.0, right - 2.0, y + 6.0), frac, fill)
        y += 34.0

    c.text((left, y), "Test notifications", "regular", 12.5, p.txt_sec,
           anchor="lm")
    _pill_button(c, p, (left + 160.0, y - 13.0, left + 250.0, y + 13.0),
                 "Warning", theme.hexc("C9A227"), theme.BLACK)
    _pill_button(c, p, (left + 260.0, y - 13.0, left + 350.0, y + 13.0),
                 "Critical", theme.hexc("E7352B"), theme.WHITE)

    # ── Test Results ─────────────────────────────────────────────────────────
    box = _card(c, p, sh, 120.0, "Test Results")
    left, right = box[0] + 16.0, box[2] - 16.0
    c.text((left, box[1] + 60.0), "Show PASS / WARN / FAIL result overlay",
           "regular", 13.0, p.txt_pri, anchor="lm")
    _toggle(c, p, right, box[1] + 60.0, True)
    c.text((left, box[1] + 96.0), "Preview overlay", "regular", 12.5, p.txt_sec,
           anchor="lm")
    x = right - 3 * 84.0 - 16.0
    for label, fill, fg in (("PASS", p.success, theme.WHITE),
                            ("WARN", theme.hexc("C9A227"), theme.BLACK),
                            ("FAIL", theme.hexc("E7352B"), theme.WHITE)):
        _pill_button(c, p, (x, box[1] + 84.0, x + 78.0, box[1] + 108.0),
                     label, fill, fg)
        x += 84.0

    # ── Window ───────────────────────────────────────────────────────────────
    box = _card(c, p, sh, 92.0, "Window")
    left, right = box[0] + 16.0, box[2] - 16.0
    c.text((left, box[1] + 58.0), "Close to system tray", "regular", 13.0,
           p.txt_pri, anchor="lm")
    _toggle(c, p, right, box[1] + 58.0, True)
    c.text((left, box[1] + 78.0),
           "Closing the last window keeps Diskoria monitoring from the tray",
           "regular", 11.5, p.txt_sec, anchor="lm")


def about(c: Canvas, p: Palette):
    sh = shell(c, p, "about")
    w.page_header(c, p, sh, "About", "Version information and updates",
                  action="Check for updates", action_icon="CLOUD_ARROW_DOWN")

    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + 172.0)
    c.rect(box, fill=p.bg_pri, radius=theme.CARD_RADIUS, outline=p.border,
           width=1.0)
    c.image("appicon", (box[0] + 20.0, box[1] + 22.0, box[0] + 132.0,
                        box[1] + 134.0))

    tx = box[0] + 166.0
    c.text((tx, box[1] + 30.0), "Version:", "bold", 13.0, p.txt_pri, anchor="lm")
    c.text((tx + 66.0, box[1] + 30.0), "1.6.1", "regular", 13.0, p.txt_pri,
           anchor="lm")

    # The Installed / Portable chip -- accent-filled, so its caption takes
    # txt_on_accent rather than a hard-coded white.
    chip = "Portable"
    cw = c.measure(chip, "regular", 11.5) + 18.0
    c.rect((tx + 116.0, box[1] + 21.0, tx + 116.0 + cw, box[1] + 39.0),
           fill=p.accent, radius=4.0)
    c.text((tx + 116.0 + cw / 2.0, box[1] + 30.0), chip, "regular", 11.5,
           p.txt_on_accent, anchor="mm")

    c.text((tx, box[1] + 61.0), "URL:", "bold", 13.0, p.txt_pri, anchor="lm")
    c.text((tx + 40.0, box[1] + 61.0), "https://kznjk.com/", "regular", 13.0,
           p.accent, anchor="lm")

    bw = c.measure("Support me on Ko-fi", "regular", 12.5) + 46.0
    c.rect((tx, box[1] + 86.0, tx + bw, box[1] + 118.0), fill=p.bg_sec,
           radius=6.0, outline=p.border, width=1.0)
    c.icon_label((tx + 14.0, box[1] + 102.0), "HEART", "Support me on Ko-fi",
                 13.0, 12.5, p.txt_pri, gap=8.0)

    c.line((tx, box[1] + 134.0), (box[2] - 20.0, box[1] + 134.0),
           with_alpha(p.border, 140), 1.0)
    c.text((tx, box[1] + 152.0), "© 2026 Steve Kzenjak", "regular", 11.5,
           p.txt_sec, anchor="lm")


SCENES = {
    "settings-page": settings,
    "about-page": about,
}
