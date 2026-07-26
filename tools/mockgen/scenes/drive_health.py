"""Drive Health scenes -- one per drive kind, because the page differs by kind.

Three drives give three genuinely different pages: a SATA drive gets the ATA
attribute grid, an NVMe drive a vitals list, and a USB drive nothing at all.
That is the single most confusing thing about this page, so the wiki shows all
three rather than describing the difference.

The attribute values mirror demo.rs `health_report`.
"""

from __future__ import annotations

import math

import theme
import widgets as w
from core.canvas import Canvas
from core.charts import ChartStyle, line_chart
from core.colors import with_alpha
from theme import Palette

from scenes.shared import DISK0, DISK1, DISK2, drive_picker, shell

# (id, name, cur, worst, thr, raw, status) -- demo.rs health_report(1).
# status: "good" | "warn" | "info"
ATTRS = [
    # Seagate/WD pack a *rate* into 0x01's raw, not an error count, so it is
    # large and non-zero on a healthy drive. KI-27 stopped the app reading that
    # as a count (it warned amber on every such drive) and gave demo.rs the real
    # value. 0x09's raw is packed too, but decodes to the same 14,226 shown.
    (0x01, "Read Error Rate", 118, 99, 6, "120,202,145", "good"),
    (0x03, "Spin-Up Time", 96, 96, 0, "0", "good"),
    (0x04, "Start/Stop Count", 100, 100, 20, "1,883", "info"),
    (0x05, "Reallocated Sectors", 96, 96, 10, "24", "warn"),
    (0x07, "Seek Error Rate", 84, 60, 30, "0", "good"),
    (0x09, "Power-On Hours", 84, 84, 0, "14,226", "info"),
    (0x0A, "Spin Retry Count", 100, 100, 20, "0", "good"),
    (0x0C, "Power Cycle Count", 99, 99, 20, "1,883", "info"),
    (0xBB, "Uncorrectable Error Count", 100, 100, 0, "0", "good"),
    (0xBE, "Airflow Temperature", 62, 45, 0, "38", "info"),
    (0xC1, "Load Cycle Count", 99, 99, 0, "2,014", "info"),
    (0xC5, "Current Pending Sectors", 100, 100, 0, "8", "warn"),
]

NVME_VITALS = [
    ("Temperature", "41°C  (0 - 70°C)", 41 / 70.0, "warning"),
    ("Wear Level", "4%", 0.04, "success"),
    ("Available Spare", "100% (threshold 10%)", None, None),
    ("Power-On Hours", "2,137 hours (89 days)", None, None),
    ("Power Cycles", "412", None, None),
    ("Data Written", "13.34 TiB", None, None),
    ("Unsafe Shutdowns", "7", None, None),
    ("Media Errors", "0", None, None),
    ("Critical Warning", "None", None, None),
]

ATA_VITALS = [
    ("Temperature", "38°C  (0 - 70°C)", 38 / 70.0, "success"),
    ("Power-On Hours", "14,226 hours (592 days)", None, None),
    ("Power Cycles", "1,883", None, None),
]


def _header(c: Canvas, p: Palette, drive):
    sh = shell(c, p, "drive-health")
    w.page_header(c, p, sh, "Drive Health",
                  "Monitor drive health by viewing self-reported diagnostics.",
                  action="Export Log", action_icon="FILETYPE_HTML")
    drive_picker(c, p, sh, drive)
    return sh


def _vitals(c: Canvas, p: Palette, sh: w.Shell, rows) -> None:
    w.section_label(c, p, sh, "Vitals", badge="LIVE")
    h = 26.0 * len(rows) + 24.0
    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + h)
    w.card(c, p, box)
    label_r = sh.x() + 250.0
    y = sh.cursor + 24.0
    for label, value, frac, tone in rows:
        c.text((label_r, y), label, "regular", 13.0, p.txt_sec, anchor="rm")
        if frac is None:
            c.text((label_r + 14.0, y), value, "regular", 13.0, p.txt_pri,
                   anchor="lm")
        else:
            bx0, bx1 = label_r + 14.0, sh.right() - 190.0
            c.rect((bx0, y - 4.0, bx1, y + 4.0), fill=p.bg_sec, radius=4.0)
            fill = p.success if tone == "success" else p.warning
            c.rect((bx0, y - 4.0, bx0 + (bx1 - bx0) * frac, y + 4.0),
                   fill=fill, radius=4.0)
            c.text((bx1 + 14.0, y), value, "regular", 13.0, p.txt_pri,
                   anchor="lm")
        y += 26.0
    sh.cursor = box[3] + 18.0


def _attributes(c: Canvas, p: Palette, sh: w.Shell) -> None:
    """The ATA attribute cards, two to a row, each with a status stripe."""
    c.text((sh.x(), sh.cursor), "Attributes", "regular", 13.0, p.txt_sec,
           anchor="la")
    c.text((sh.x() + 74.0, sh.cursor + 6.0), theme.ICON["QUESTION"], "icon",
           12.0, p.txt_sec, anchor="mm")
    sh.cursor += 22.0

    card_w = (sh.width() - 12.0) / 2.0
    card_h = 78.0
    tone = {"good": p.success, "warn": p.warning, "info": p.accent}
    for i, (aid, name, cur, worst, thr, raw, status) in enumerate(ATTRS):
        col, row = i % 2, i // 2
        x0 = sh.x() + col * (card_w + 12.0)
        y0 = sh.cursor + row * (card_h + 10.0)
        box = (x0, y0, x0 + card_w, y0 + card_h)
        w.card(c, p, box)
        # The status stripe down the left edge -- the fastest read on the page.
        c.rect((x0, y0 + 6.0, x0 + 3.0, y0 + card_h - 6.0),
               fill=tone[status], radius=2.0)
        c.text((x0 + 14.0, y0 + 16.0), name, "bold", 13.0, p.txt_pri,
               anchor="lm")
        c.text((box[2] - 12.0, y0 + 16.0), "%02X" % aid, "regular", 10.5,
               p.txt_sec, anchor="rm")
        cells = [("Cur", str(cur)), ("Wst", str(worst)),
                 ("Thr", str(thr)), ("Raw", raw)]
        step = (card_w - 28.0) / 4.0
        for j, (k, v) in enumerate(cells):
            cx = x0 + 14.0 + step * j + step / 2.0
            c.text((cx, y0 + 38.0), k, "regular", 10.0, p.txt_sec, anchor="mm")
            col_v = tone[status] if k == "Raw" and status != "good" else (
                p.success if k == "Raw" else p.txt_pri)
            c.text((cx, y0 + 56.0), v, "bold", 13.0, col_v, anchor="mm")
    sh.cursor += math.ceil(len(ATTRS) / 2) * (card_h + 10.0) + 8.0


def nvme(c: Canvas, p: Palette):
    sh = _header(c, p, DISK0)
    _vitals(c, p, sh, NVME_VITALS)


def ata(c: Canvas, p: Palette):
    sh = _header(c, p, DISK1)
    _vitals(c, p, sh, ATA_VITALS)
    _attributes(c, p, sh)


def usb(c: Canvas, p: Palette):
    """No SMART over USB. A limit of the connection, not a verdict on the drive."""
    sh = _header(c, p, DISK2)
    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + 56.0)
    w.card(c, p, box)
    c.text((sh.x() + 16.0, sh.cursor + 28.0), theme.ICON["NAV_DRIVE_HEALTH"],
           "icon", 16.0, p.txt_sec, anchor="lm")
    c.text((sh.x() + 44.0, sh.cursor + 28.0),
           "SMART is not available over USB connections.", "regular", 13.0,
           p.txt_pri, anchor="lm")
    sh.cursor = box[3] + 18.0
    _history(c, p, sh, warm=False)


def _history(c: Canvas, p: Palette, sh: w.Shell, *, warm: bool) -> None:
    """The temperature chart, filled by background monitoring rather than by
    this page. Empty until monitoring has polled at least once."""
    c.text((sh.x(), sh.cursor), "Temperature History", "regular", 13.0,
           p.txt_sec, anchor="la")
    sh.cursor += 22.0

    tabs = ["1 h", "6 h", "12 h", "24 h", "7 d"]
    x = sh.x()
    for i, label in enumerate(tabs):
        tw = 52.0
        on = i == 3
        c.rect((x, sh.cursor, x + tw, sh.cursor + 24.0),
               fill=p.accent if on else p.bg_pri, radius=4.0,
               outline=None if on else p.border, width=1.0)
        c.text((x + tw / 2.0, sh.cursor + 12.0), label, "regular", 11.5,
               p.txt_on_accent if on else p.txt_sec, anchor="mm")
        x += tw + 8.0
    sh.cursor += 36.0

    pts = []
    for i in range(288):                       # 24 h at 5-minute samples
        hrs = i * 5.0 / 60.0
        base = 44.0 if warm else 33.0
        pts.append([hrs, base + (11.0 if warm else 2.0) * (i / 288.0)
                    + 3.5 * math.cos(hrs / 24.0 * math.tau)])
    box = (sh.x(), sh.cursor, sh.right(), sh.cursor + 190.0)
    st = ChartStyle(bg=p.bg_pri, grid=with_alpha(p.border, 70), axis=p.border,
                    text=p.txt_sec, line=p.accent, pad_l=54.0)
    line_chart(c, box, pts, st, x_max=24.0, y_max=70.0, y_label="°C")
    sh.cursor = box[3] + 18.0


def history(c: Canvas, p: Palette):
    sh = _header(c, p, DISK1)
    _vitals(c, p, sh, ATA_VITALS)
    _history(c, p, sh, warm=True)


SCENES = {
    "drive-health-nvme": nvme,
    "drive-health-ata": ata,
    "drive-health-usb": usb,
    "drive-health-history": history,
}
