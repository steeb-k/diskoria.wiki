"""The invented machine, and the shell every scene starts from.

One fictional machine, reused across every image so the wiki reads as a single
session. It mirrors `diskoria/src/demo.rs` exactly, so a reference capture taken
with --demo-drives shows the same disks these mockups draw. No real model,
serial, volume label or drive letter of the author's appears.

Disk 1 deliberately reports Windows predict-fail HEALTHY while its SMART
attributes warn. That is real Windows behaviour, and it is the discrepancy the
Drive Health page exists to explain -- the wiki needs a drive that shows it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import theme
import widgets as w
from core.canvas import Canvas
from theme import Palette


@dataclass
class Drive:
    number: int
    model: str
    size: str
    media: str
    bus: str
    letters: str
    style: str
    health: str | None = None      # the "Drive Health:" line, or None
    chips: list = field(default_factory=list)
    # The Benchmark page lists VOLUMES, so its combo's first row reads
    # "<mount> \u2014 <model>" instead of "Drive N \u2014 <model>" (speed.rs).
    title_override: str | None = None

    def title(self) -> str:
        return self.title_override or f"Drive {self.number} \u2014 {self.model}"


DISK0 = Drive(0, "Aurora NX-1000 1TB", "932 GB", "SSD", "NVMe",
              "C:\\", "GPT", "96% remaining",
              chips=[("932 GB", "size"), ("SSD", "media"), ("NVMe", "bus")])
DISK1 = Drive(1, "Meridian ST2000-CX", "1.82 TB", "HDD", "SATA",
              "D:\\", "GPT", None,
              chips=[("1.82 TB", "size"), ("HDD", "media"), ("SATA", "bus")])
DISK2 = Drive(2, "Corvid Pocket 32GB", "29 GB", "Flash", "USB",
              "E:\\", "MBR", None,
              chips=[("29 GB", "size"), ("Flash", "media"), ("USB", "bus")])

DRIVES = [DISK0, DISK1, DISK2]


def shell(c: Canvas, p: Palette, active: str, *, alt_held: bool = False,
          locked: str | None = None) -> w.Shell:
    """Window, title bar, sidebar and content pane -- every scene opens with it."""
    win = w.window_base(c, p)
    w.sidebar(c, p, win, active, alt_held=alt_held, locked=locked)
    w.titlebar(c, p, win)
    return w.content_pane(c, p, win)


def drive_picker(c: Canvas, p: Palette, sh: w.Shell, drive: Drive, *,
                 busy: bool = False, disabled: bool = False) -> None:
    """The refresh button and the two-row drive combo, as one row.

    `disabled` is the running-test state: the app wraps the combo in
    `add_enabled_ui(!any_test_running())`, so you cannot change target
    mid-test and the whole row greys out.
    """
    row_h = 56.0
    left = sh.x()
    w.refresh_button(c, p, (left + 12.0, sh.cursor + row_h / 2.0),
                     busy=busy or disabled)
    w.drive_combo(c, p, (left + 36.0, sh.cursor, sh.right(), sh.cursor + row_h),
                  drive.title(), drive.chips, disabled=disabled)
    sh.cursor += row_h + 16.0


def drive_info_card(c: Canvas, p: Palette, sh: w.Shell, drive: Drive) -> None:
    """Drive Letters / Partition Style / Drive Health, as the test pages show."""
    rows = [
        ("Drive Letters: ", drive.letters, None),
        ("Partition Style: ", drive.style, None),
    ]
    if drive.health:
        rows.append(("Drive Health:  ", drive.health, p.success))
    w.kv_card(c, p, sh, rows)
