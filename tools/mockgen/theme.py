"""Design tokens for Diskoria, transcribed from diskoria/src/theme.rs.

Every value here has a counterpart in the app's source. Where the app computes a
colour at runtime, the computation is reproduced rather than the result baked in,
so a change in the app can be tracked by changing one number here.

Values marked MEASURED were taken off a real capture with tools/probe.py because
the source does not state them, or states something that is not what lands on
screen. See mockgen/README.txt for the scans behind each one.

DARK THEME ONLY is what the wiki ships. `light()` is kept working so core stays
exercised in both modes, but no light image is published.
"""

from __future__ import annotations

import glob
import os
from dataclasses import dataclass
from pathlib import Path

from core import assets
from core.colors import (  # noqa: F401  -- re-exported as this app's vocabulary
    BLACK,
    RGBA,
    WHITE,
    black_alpha,
    blend,
    blend_linear,
    hexc,
    text_on_min,
    tint,
    white_alpha,
    with_alpha,
)

# The egui this app is built against. See core/egui.py -- 0.29 and 0.31 have
# identical defaults, but the key is kept honest.
EGUI_VERSION = "0.31"

# app_settings.rs ACCENT_PALETTE[0] "Waltz". The app reads the accent live from
# DWM (theme.rs:124-138); mockups pin this so output does not change with the
# host's Windows theme. Reference captures pin the same value via --demo-accent.
FALLBACK_ACCENT: RGBA = hexc("8E44AD")

# app_settings.rs ACCENT_PALETTE / ACCENT_PALETTE_LABELS (dance-themed).
ACCENT_PALETTE = [
    (hexc("8E44AD"), "Waltz"),
    (hexc("3498DB"), "Foxtrot"),
    (hexc("2ECC71"), "Samba"),
    (hexc("1ABC9C"), "Bossa Nova"),
    (hexc("F1C40F"), "Cha-Cha"),
    (hexc("E67E22"), "Flamenco"),
    (hexc("E74C3C"), "Tango"),
    (hexc("A0A0A0"), "Quickstep"),
]

# theme.rs:64
MIN_ON_ACCENT_CONTRAST = 3.0

# MEASURED off captures with three pinned accents (8E44AD -> #412B4B,
# 3498DB -> #28445B, F1C40F -> #635323), all within +/-1 per channel, composited
# in LINEAR light. The source says from_rgba_premultiplied(accent, 38) = 0.149;
# total error across the three accents is 29 at that value against 6 here.
# See README.txt and the app's known-issues KI-25.
NAV_SELECTED_ALPHA = 0.128


# -------------------------------------------------------------------- palette


@dataclass(frozen=True)
class Palette:
    """theme.rs `Theme::new`, plus the Visuals overrides at :145-177.

    Carries Diskoria's own token names AND the toolkit's shared vocabulary,
    because core/egui.py and core/tables.py duck-type on the latter.
    """

    name: str
    accent: RGBA
    # Diskoria's own names
    bg_pri: RGBA
    bg_sec: RGBA
    sb_bg: RGBA
    txt_pri: RGBA
    txt_sec: RGBA
    border: RGBA
    hover: RGBA
    caption_strip: RGBA
    # Shared vocabulary, so core widgets work unchanged
    input_bg: RGBA
    content_card_bg: RGBA
    panel_fill: RGBA
    sidebar_bg: RGBA
    subtle_text: RGBA
    icon_color: RGBA
    weak_text: RGBA
    panel_border: RGBA
    segment_track_bg: RGBA
    success: RGBA
    danger: RGBA
    warning: RGBA

    @property
    def txt_on_accent(self) -> RGBA:
        """theme.rs:67-73. A THRESHOLD rule, not max-contrast: keep white until
        it drops below 3.0 against the accent, then flip to black. Never draw a
        hard-coded white on an accent fill -- the accent can be any colour the
        user picks, including white."""
        return text_on_min(self.accent, MIN_ON_ACCENT_CONTRAST)

    def nav_selected_bg(self) -> RGBA:
        """MEASURED: the selected sidebar row, accent over sb_bg in linear light.

        An sRGB blend reproduces the purple accent exactly and is still wrong for
        every other accent -- see the trap written up in README.txt.
        """
        return blend_linear(self.sb_bg, self.accent, NAV_SELECTED_ALPHA)


def dark(accent: RGBA = FALLBACK_ACCENT) -> Palette:
    return Palette(
        name="dark",
        accent=accent,
        bg_pri=hexc("202020"),        # theme.rs:27  BG_PRI_D
        bg_sec=hexc("2D2D2D"),        # theme.rs:28  BG_SEC_D
        sb_bg=hexc("252525"),         # theme.rs:29  SB_BG_D
        txt_pri=WHITE,                # theme.rs:30
        txt_sec=hexc("9E9E9E"),       # theme.rs:31  TXT_SEC_D
        border=hexc("5A5A5A"),        # theme.rs:32  BORDER_D
        hover=white_alpha(22),        # theme.rs:105
        # MEASURED, and confirmed at chrome.rs:466-473: the min/max/close trio
        # sits on its own darker backing, not on the titlebar colour.
        caption_strip=hexc("121212"),
        input_bg=hexc("202020"),      # vis.extreme_bg_color = bg_pri
        content_card_bg=hexc("202020"),
        panel_fill=hexc("2D2D2D"),
        sidebar_bg=hexc("252525"),
        subtle_text=hexc("9E9E9E"),
        icon_color=WHITE,
        weak_text=hexc("6E6E6E"),
        panel_border=hexc("5A5A5A"),
        segment_track_bg=hexc("202020"),
        success=hexc("2ECC71"),       # test_result_overlay.rs:28
        danger=hexc("E7352B"),        # test_result_overlay.rs:30
        warning=hexc("F1C40F"),       # test_result_overlay.rs:29
    )


def light(accent: RGBA = FALLBACK_ACCENT) -> Palette:
    """Kept working, but the wiki publishes dark images only."""
    return Palette(
        name="light",
        accent=accent,
        bg_pri=hexc("F3F3F3"),        # theme.rs:20  BG_PRI_L
        bg_sec=hexc("FFFFFF"),        # theme.rs:21  BG_SEC_L
        sb_bg=hexc("F9F9F9"),         # theme.rs:22  SB_BG_L
        txt_pri=hexc("1A1A1A"),       # theme.rs:23  TXT_PRI_L
        txt_sec=hexc("5C5C5C"),       # theme.rs:24  TXT_SEC_L
        border=hexc("BEBEBE"),        # theme.rs:25  BORDER_L
        hover=black_alpha(12),        # theme.rs:117
        caption_strip=hexc("DEDEDE"),  # chrome.rs:470  from_rgb(222,222,222)
        input_bg=hexc("F3F3F3"),
        content_card_bg=hexc("F3F3F3"),
        panel_fill=hexc("FFFFFF"),
        sidebar_bg=hexc("F9F9F9"),
        subtle_text=hexc("5C5C5C"),
        icon_color=hexc("1A1A1A"),
        weak_text=hexc("9A9A9A"),
        panel_border=hexc("BEBEBE"),
        segment_track_bg=hexc("F3F3F3"),
        success=hexc("2ECC71"),
        danger=hexc("E7352B"),
        warning=hexc("F1C40F"),
    )


PALETTES = {"dark": dark, "light": light}

# theme.rs:34 -- the only red in the chrome.
CLOSE_HOVER_BG = hexc("C42B1C")


# --------------------------------------------------------------------- metrics

# theme.rs:6-18. Every one CONFIRMED by a run-scan; see README.txt.
TITLEBAR_H = 32.0
BTN_W = 46.0
NEWWIN_W = 126.0
CONTROLS_W = NEWWIN_W + 3.0 * BTN_W      # 264
SIDE_PANEL_W = 240.0
CONTENT_MARGIN = 24.0
MAX_CONTENT_W = 800.0

# The window these mockups draw. Wide enough that the content column reaches
# MAX_CONTENT_W and centres, which is the layout a reader sees maximised, and
# the size the reference captures were taken at.
WINDOW_W = 1280.0
WINDOW_H = 860.0

# app.rs -- sidebar nav
NAV_ROW_H = 40.0
NAV_SELECT_BAR_W = 6.0                   # CONFIRMED: row y=396 shows x 0..6
NAV_ICON_X = 24.0
NAV_TEXT_X = 52.0

# chrome.rs:420 -- the accent button's bottom-left corner rounds, so it and the
# glyph trio read as one connected pill.
NEWWIN_CORNER = 8.0

# app.rs:115-124 -- sector map
SECTOR_GRID_COLS = 50
SECTOR_CELL_GAP = 1.0
SECTOR_MAP_PAD = 16.0
SECTOR_LEGEND_GAP = 10.0
SECTOR_LEGEND_ROW_H = 22.0

# surface_test.rs:32-33
TOTAL_UI_BLOCKS = 1000
SLOW_THRESHOLD_MS = 200.0

# theme.rs -- content cards. MEASURED until the app grew real tokens for these
# (KI-18 moved card geometry into theme.rs alongside card.rs::CardLayout); now
# read from the source like everything else. The measured values agreed.
CARD_RADIUS = 8.0      # theme.rs CARD_RADIUS
CARD_PAD_X = 16.0      # theme.rs CARD_PAD
# Gap between stacked cards -- theme.rs CARD_GAP. CardLayout takes its lead gap
# as CARD_GAP - item_spacing.y (12 - 3 = 9) and end() re-appends the 3, so
# frame-to-frame is exactly CARD_GAP. Before KI-18 the app ran 15 px between
# most Settings cards and 27 px under Monitoring, and this file drew a flat 18.
CARD_GAP = 12.0

# app.rs:122-124
SECTION_GAP = 14.0


# ---------------------------------------------------------------------- icons
#
# Bootstrap Icons v1.11 private-use area, transcribed from diskoria/src by
# CODEPOINT -- the source is the authority, and every entry names where it came
# from. Written as escapes rather than literal glyphs so this file stays ASCII
# and the codepoints stay auditable against the Rust.
#
# The KEYS are this toolkit's names for the roles. They are NOT verified against
# Bootstrap's upstream icon-name table; the app does not name them either.

ICON = {
    # Sidebar nav -- app.rs:62-71
    "NAV_DRIVE_HEALTH": "\uf473",
    "NAV_SECTOR_READ": "\uf3f8",
    "NAV_SECTOR_WRITE": "\uf33b",
    "NAV_BENCHMARK": "\uf57f",
    "NAV_ABOUT": "\uf431",
    "NAV_SETTINGS": "\uf3e5",
    # Chrome and controls
    "WINDOW_PLUS": "\uf6d0",       # chrome.rs:441 -- the New Window button
    "REFRESH": "\uf116",           # drive_selector.rs:33 ICON_REFRESH
    "EXPORT": "\uf30a",            # app.rs:4288 -- the chart export button
    "CLOUD_ARROW_DOWN": "\uf295",  # update download
    "FILETYPE_HTML": "\uf3e9",     # smart_health_page.rs:23 -- Export Log
    "WARNING": "\uf333",           # smart_health_page.rs:25
    "QUESTION": "\uf505",          # smart_health_page.rs:26 -- the ? affordance
    "SHIELD": "\uf337",            # destructive.rs:120 "I Understand, Continue"
    "HEART": "\uf415",             # about.rs:292 -- Ko-fi
}


# drive_selector.rs:42-69 -- chip colours are FIXED per media/bus kind, not
# derived from the accent. NVMe's purple happens to equal the default accent,
# which makes it look accent-derived in a screenshot. It is not: change the
# accent and the chips stay put.
CHIP_MEDIA = {
    "HDD": hexc("34495E"),
    "SSD": hexc("2980B9"),
    "SD card": hexc("27AE60"),
    "Flash": hexc("9B59B6"),
    "eMMC": hexc("1ABC9C"),
    "Unknown": hexc("7F8C8D"),
}
CHIP_BUS = {
    "NVMe": hexc("8E44AD"),
    "SATA": hexc("16A085"),
    "USB": hexc("E67E22"),
    "UFS": hexc("3498DB"),
}
# The size chip INVERTS the theme: bg = txt_pri, fg = bg_pri
# (drive_selector.rs:69). On dark that is a white pill with dark text -- the
# brightest thing in the row, which is why the size reads as the headline fact.

# app.rs:62-71 and nav_mnemonic_char(). (page key, label, icon, mnemonic)
NAV_TOP = [
    ("drive-health", "Drive Health", "NAV_DRIVE_HEALTH", "H"),
    ("sector-read", "Sector Read Test", "NAV_SECTOR_READ", "R"),
    ("sector-write", "Sector Write Test", "NAV_SECTOR_WRITE", "W"),
    ("benchmark", "Benchmark", "NAV_BENCHMARK", "B"),
]
NAV_BOTTOM = [
    ("about", "About", "NAV_ABOUT", "A"),
    ("settings", "Settings", "NAV_SETTINGS", "S"),
]


# ---------------------------------------------------------------------- assets


def app_repo() -> Path:
    """Where the app's fonts and logo live.

    Override with DISKORIA_REPO. Defaults to a sibling checkout, which is how
    the wiki and the app sit on the author's machine.
    """
    env = os.environ.get("DISKORIA_REPO")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[3] / "diskoria"


def bootstrap_icons_ttf() -> Path:
    """The app ships bootstrap-icons.woff2 and a build step converts it to TTF.

    Pillow needs the TTF, so this globs the cargo out/ directory -- the file does
    not exist until the app has been built at least once, hence the explicit
    error rather than a confusing font failure later.
    """
    env = os.environ.get("DISKORIA_ICON_TTF")
    if env:
        return Path(env)
    pattern = str(app_repo() / "diskoria/target/*/build/diskoria-*/out/bootstrap-icons.ttf")
    hits = sorted(glob.glob(pattern))
    if not hits:
        raise SystemExit(
            "Could not find bootstrap-icons.ttf.\n"
            f"Looked for: {pattern}\n"
            "Build the app once (cargo build) so its build script converts the\n"
            "shipped woff2, or set DISKORIA_ICON_TTF."
        )
    return Path(hits[-1])


FONT_FILES = {
    "regular": "diskoria/fonts/Inter-Regular.ttf",
    "bold": "diskoria/fonts/Inter-Bold.ttf",
}


def font_path(kind: str) -> Path:
    if kind in ("icon", "icon_bold", "icon_fill"):
        # Bootstrap Icons ships one weight; all three roles map to it.
        return bootstrap_icons_ttf()
    if kind == "extrabold":
        # Diskoria has no ExtraBold -- Simulacra did. Fall back to Bold rather
        # than fail: the toolkit may ask, this app simply does not have one.
        kind = "bold"
    rel = FONT_FILES.get(kind)
    if rel is None:
        raise SystemExit(f"No font registered for role {kind!r}")
    p = app_repo() / rel
    if not p.exists():
        raise SystemExit(f"Missing font {p}.\nSet DISKORIA_REPO to the app checkout.")
    return p


def logo_path() -> Path:
    p = app_repo() / "assets/applogo.png"
    if not p.exists():
        raise SystemExit(f"Missing logo {p}. Set DISKORIA_REPO.")
    return p


def appicon_path() -> Path:
    """The About card's icon -- a different image from the sidebar logo."""
    p = app_repo() / "assets/appicon2.ico"
    if not p.exists():
        raise SystemExit(f"Missing app icon {p}. Set DISKORIA_REPO.")
    return p


# Hand this app's fonts, icons and images to the portable core. Importing this
# module is what registers them, which is why every entry point imports theme.
assets.use(assets.Assets(
    font_path=font_path,
    icons=ICON,
    images={"logo": logo_path, "appicon": appicon_path},
))
