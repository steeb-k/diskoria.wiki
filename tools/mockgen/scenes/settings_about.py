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


def _toggle(c: Canvas, p: Palette, row, on: bool) -> None:
    """widgets.rs paint_toggle -- a 44x24 track, right-aligned in the row.

    The knob takes txt_on_accent, not a hard-coded white: the track is the
    accent, and the accent can be any colour the user picks.
    """
    x1, y0 = row[2], row[1] + (34.0 - 24.0) / 2.0
    x0 = x1 - 44.0
    c.rect((x0, y0, x1, y0 + 24.0), fill=p.accent if on else p.border,
           radius=12.0)
    knob_x = (x1 - 14.0 if on else x0 + 4.0) + 8.0
    c.circle((knob_x, y0 + 12.0), 9.0,
             fill=p.txt_on_accent if on else theme.WHITE)


def _slider(c: Canvas, p: Palette, row, frac: float, fill) -> None:
    """app.rs -- a 20px track inset 240 from the label, with a r=6 knob.

    The track is `border`, not txt_sec, and the knob is the same colour as the
    filled part: temperature-critical runs red while the other two take the
    accent, so severity reads at a glance.
    """
    x0 = row[0] + 240.0
    x1 = row[0] + (row[2] - row[0]) - 250.0 + 240.0
    y0 = row[1] + (34.0 - 20.0) / 2.0
    c.rect((x0, y0, x1, y0 + 20.0), fill=p.border, radius=2.0)
    c.rect((x0, y0, x0 + (x1 - x0) * frac, y0 + 20.0), fill=fill, radius=2.0)
    c.circle((x0 + (x1 - x0) * frac, y0 + 10.0), 6.0, fill=fill)


def _pill_button(c: Canvas, p: Palette, box, label: str, fill, fg) -> None:
    c.rect(box, fill=fill, radius=5.0)
    c.text(((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0), label,
           "regular", 12.5, fg, anchor="mm")


def settings(c: Canvas, p: Palette):
    sh = shell(c, p, "settings")
    pad = theme.CARD_PAD_X
    row_h = 34.0

    # ── Theme AND Accent, behind one frame ───────────────────────────────────
    # app.rs draw_settings_theme: "One frame, two titled sections." The two used
    # to be separate cards and this file still drew them that way; the gap the
    # app now reserves between the sections is the pad-gap-pad it would have
    # taken up as two frames (app.rs:5149).
    box, rows = w.card_stack(c, p, sh, [
        (w.TITLE, "Theme"),
        (w.ROW, 34.0),                              # theme segmented control
        (w.GAP, pad + theme.CARD_GAP + pad),
        (w.TITLE, "Accent"),
        (w.ROW, 34.0),                              # accent-source segments
        (w.GAP, pad),
        (w.ROW, 26.0),                              # the palette swatches
        (w.GAP, pad),
        (w.ROW, 10.0),                              # "Custom hex" label
        (w.ROW, 34.0),                              # the hex field
    ])
    theme_seg, accent_seg, swatches, hex_label, hex_field = rows

    for seg_box, options, chosen in ((theme_seg, ["Auto", "Dark", "Light"], "Auto"),
                                     (accent_seg, ["Windows accent", "Palette"],
                                      "Palette")):
        egui.segmented(c, p, seg_box, options, chosen, radius=6.0,
                       thumb_radius=6.0, thumb_inset=0.0, size=13.0,
                       track=p.bg_sec, on_text=p.txt_on_accent,
                       off_text=p.txt_pri)

    # Swatch geometry is computed the way the app computes it: eight of them
    # across the row, 8px apart, clamped to 26 -- which is what a 752px card
    # gives. The selected one is ringed in txt_pri, not the accent.
    sw_gap = 8.0
    sw_size = min(max((swatches[2] - swatches[0] - sw_gap * 7.0) / 8.0, 16.0),
                  26.0)
    sx = swatches[0]
    for colour, _name in theme.ACCENT_PALETTE:
        c.rect((sx, swatches[1], sx + sw_size, swatches[1] + sw_size),
               fill=colour, radius=4.0,
               outline=p.txt_pri if colour == p.accent else p.border,
               width=2.0 if colour == p.accent else 1.5)
        sx += sw_size + sw_gap

    # The label sits ON the row's top edge -- the row only reserves the 10px
    # down to the field, so the text overhangs into the padding above it.
    c.text((hex_label[0], hex_label[1]), "Custom hex (#RRGGBB)", "regular",
           13.0, p.txt_pri, anchor="lm")
    c.rect(hex_field, fill=p.bg_sec)
    c.line((hex_field[0], hex_field[3]), (hex_field[2], hex_field[3]),
           p.accent, 1.5)
    c.text((hex_field[0] + 8.0, (hex_field[1] + hex_field[3]) / 2.0), "#8E44AD",
           "regular", 13.0, p.txt_pri, anchor="lm")

    # ── Monitoring ───────────────────────────────────────────────────────────
    # Seven rows with monitoring on. With it off the app ends the card after the
    # USB toggle -- that one and the poll interval say *which* drives are
    # watched rather than how closely, so they stay -- and the frame genuinely
    # shrinks (KI-18).
    box, rows = w.card_stack(c, p, sh, [(w.TITLE, "Monitoring")]
                             + [(w.ROW, row_h)] * 7,
                             gap_before=theme.CARD_GAP)
    enable, poll, usb, warn, crit, wear, notify = rows

    c.text((enable[0], (enable[1] + enable[3]) / 2.0),
           "Enable background monitoring", "regular", 13.0, p.txt_pri,
           anchor="lm")
    _toggle(c, p, enable, True)

    # The secondary rows label from the row's top + h/2 - 7, LEFT_TOP: a 12px
    # label sitting just above the control's centre line, not centred on it.
    c.text((poll[0], poll[1] + row_h / 2.0 - 7.0), "Poll interval", "regular",
           12.0, p.txt_sec, anchor="la")
    egui.segmented(c, p, (poll[0] + 130.0, poll[1] + (row_h - 24.0) / 2.0,
                          poll[2], poll[1] + (row_h + 24.0) / 2.0),
                   ["1 min", "3 min", "5 min", "10 min"], "3 min", radius=6.0,
                   thumb_radius=6.0, thumb_inset=0.0, size=12.0,
                   track=p.bg_sec, on_text=p.txt_on_accent, off_text=p.txt_pri)

    # Off, which is the shipped default: external drives are opt-in, and this
    # one switch adds them to the tray *and* to the poll.
    c.text((usb[0], (usb[1] + usb[3]) / 2.0),
           "Show USB drives in the tray", "regular", 13.0, p.txt_pri,
           anchor="lm")
    _toggle(c, p, usb, False)

    for row, label, frac, fill in (
        (warn, "Temperature warning  (60°C)", 0.60, p.accent),
        (crit, "Temperature critical  (70°C)", 0.80, theme.hexc("E74C3C")),
        (wear, "Wear level alert  (90%)", 0.80, p.accent),
    ):
        c.text((row[0], row[1] + row_h / 2.0 - 7.0), label, "regular", 12.0,
               p.txt_sec, anchor="la")
        _slider(c, p, row, frac, fill)

    c.text((notify[0], notify[1] + row_h / 2.0 - 7.0), "Test notifications",
           "regular", 12.0, p.txt_sec, anchor="la")
    btn_y = notify[1] + (row_h - 24.0) / 2.0
    # Warning is drawn at 0.85 gamma while Critical is at full strength -- the
    # app dims the unhovered warning button and leaves the critical one alone.
    _pill_button(c, p, (notify[0] + 160.0, btn_y, notify[0] + 250.0, btn_y + 24.0),
                 "Warning", theme.tint(theme.hexc("F1C40F"), 0.15, theme.BLACK),
                 theme.BLACK)
    _pill_button(c, p, (notify[0] + 258.0, btn_y, notify[0] + 348.0, btn_y + 24.0),
                 "Critical", theme.hexc("E74C3C"), theme.WHITE)

    # ── Test Results ─────────────────────────────────────────────────────────
    box, rows = w.card_stack(c, p, sh, [(w.TITLE, "Test Results"),
                                        (w.ROW, row_h), (w.ROW, row_h)],
                             gap_before=theme.CARD_GAP)
    overlay, preview = rows
    c.text((overlay[0], (overlay[1] + overlay[3]) / 2.0),
           "Show PASS / WARN / FAIL result overlay", "regular", 13.0, p.txt_pri,
           anchor="lm")
    _toggle(c, p, overlay, True)
    c.text((preview[0], (preview[1] + preview[3]) / 2.0), "Preview overlay",
           "regular", 12.0, p.txt_sec, anchor="lm")
    btn_y = preview[1] + (row_h - 24.0) / 2.0
    x = preview[2] - 3 * 80.0 - 2 * 8.0
    for label, fill, fg in (("PASS", theme.hexc("2ECC71"), theme.BLACK),
                            ("WARN", theme.hexc("F1C40F"), theme.BLACK),
                            ("FAIL", theme.hexc("E7352B"), theme.WHITE)):
        _pill_button(c, p, (x, btn_y, x + 80.0, btn_y + 24.0), label, fill, fg)
        x += 88.0

    # ── Window ───────────────────────────────────────────────────────────────
    # One 40px row carrying two lines: the setting above its consequence.
    box, rows = w.card_stack(c, p, sh, [(w.TITLE, "Window"), (w.ROW, 40.0)],
                             gap_before=theme.CARD_GAP)
    close_row = rows[0]
    mid = (close_row[1] + close_row[3]) / 2.0
    c.text((close_row[0], mid - 8.0), "Close to system tray", "regular", 13.0,
           p.txt_pri, anchor="lm")
    c.text((close_row[0], mid + 9.0),
           "Closing the last window keeps Diskoria monitoring from the tray",
           "regular", 11.0, p.txt_sec, anchor="lm")
    _toggle(c, p, (close_row[0], close_row[1] + 3.0, close_row[2],
                   close_row[3]), True)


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
    c.text((tx + 66.0, box[1] + 30.0), theme.app_version(), "regular", 13.0,
           p.txt_pri, anchor="lm")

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
