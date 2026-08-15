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
import math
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
    contrast_ratio,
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

# theme.rs:167
MIN_ON_ACCENT_CONTRAST = 3.0

# theme.rs:187-188. The accent is never painted raw: `Theme::new` runs the
# stored colour through `theme_accent` first, lightening it on dark and
# darkening it on light until it clears the surface it is drawn on. Windows does
# the same thing with its own Light/Dark accent shades -- a colour picked to read
# on white is muddy on #202020 (app known-issues KI-62, shipped in 1.7.3).
#
# The bars are asymmetric on purpose. Light uses the same UI-component 3.0 as
# MIN_ON_ACCENT_CONTRAST and so only moves accents that are invisible on white;
# dark uses the AA body-text 4.5, because a saturated mid-tone reads as muddy
# there long before it fails a contrast test.
MIN_ACCENT_ON_SURFACE_D = 4.5
MIN_ACCENT_ON_SURFACE_L = 3.0

# app.rs:4374-4381 -- the selected nav row is the accent composited over the
# sidebar fill at these alphas. NOT measured, and no longer fitted: these are the
# source's own numbers, and they land exactly once the composite uses the app's
# real blend (see `blend_raster`).
#
# This entry used to read 0.128 with a note that the source's 0.149 was worse by
# a factor of five. That was true, and the reason was the *gamma*, not the alpha:
# a fitted alpha was absorbing the error of compositing in the sRGB 2.4 curve
# when Diskoria's rasterizer uses 2.0. Fitting hid it because the fit was made
# against one accent. 1.7.3 changed the accent (KI-62) and the row came out two
# steps off, which is how the wrong model was finally caught.
NAV_SELECTED_ALPHA_D = 38 / 255.0    # from_rgba_premultiplied(accent, 38)
NAV_SELECTED_ALPHA_L = 30 / 255.0    # ... 30 on light

# MEASURED. A nav row greys out while a test is running (app.rs paint_nav_row,
# `!can_select` -- every row but the active one, plus the cross-window test lock
# of KI-17). The source says txt_pri.linear_multiply(0.35), a PREMULTIPLIED
# colour, and neither an sRGB nor a linear composite of 0.35 predicts what lands
# on screen, so this is a fitted sRGB alpha rather than a model of the app's
# arithmetic.
#
# Re-fitted for 1.7.3: the glyph reads #616161 over the new #1C1C1C sidebar
# (captures/sector-read-heatmap.png, brightest pixel in the label band, which is
# where a live row renders pure white). It was 0.284 against #636363 over the old
# #252525. Both fits are of the same peak-pixel kind, so the number moves with
# sb_bg and must be re-measured whenever that does.
NAV_LOCKED_ALPHA = 0.304


# ----------------------------------------------------------------- compositing


def blend_raster(bg: RGBA, fg: RGBA, a: float) -> RGBA:
    """Diskoria's own CPU rasterizer blend -- lib.rs:2676-2686.

    GAMMA 2.0: square to linearise, blend, square-root to encode. This is NOT
    core.blend_linear, which uses the sRGB 2.4 curve, and it is not an sRGB blend
    either. The app has no GPU and no colour-managed compositor -- it writes
    pixels itself, and this is the arithmetic it writes them with.

    Verified against two pinned accents at the source alpha, exact on all six
    channels: Waltz #AE71C7 over #1C1C1C -> #483351, and Foxtrot #3498DB over the
    same -> #214058 (tools/captures/ and captures-foxtrot/). Getting the gamma
    right is what removed the need for a per-accent fitted alpha.
    """
    inv = 1.0 - a
    out = []
    for i in range(3):
        f = (fg[i] / 255.0) ** 2
        d = (bg[i] / 255.0) ** 2
        out.append(max(0, min(255, int(math.sqrt(f * a + d * inv) * 255.0 + 0.5))))
    return (out[0], out[1], out[2], 255)


# ------------------------------------------------------------- accent shading


def _rgb_to_hsl(c: RGBA) -> tuple[float, float, float]:
    """sRGB -> HSL, all components 0..1 (hue is a turn, not degrees)."""
    r, g, b = c[0] / 255.0, c[1] / 255.0, c[2] / 255.0
    mx, mn = max(r, g, b), min(r, g, b)
    lightness = (mx + mn) / 2.0
    if mx == mn:
        return 0.0, 0.0, lightness
    d = mx - mn
    s = d / (2.0 - mx - mn) if lightness > 0.5 else d / (mx + mn)
    if mx == r:
        h = ((g - b) / d) % 6.0
    elif mx == g:
        h = (b - r) / d + 2.0
    else:
        h = (r - g) / d + 4.0
    return h / 6.0, s, lightness


def _round_half_away(v: float) -> int:
    """Rust's `f32::round`, which is NOT Python's `round`.

    Python rounds halves to even (round(2.5) == 2); Rust rounds them away from
    zero. One channel landing exactly on .5 would put the mockup a step off the
    app for that colour -- the kind of drift this file exists to prevent.
    """
    return int(math.floor(v + 0.5))


def _hsl_to_rgb(h: float, s: float, lightness: float) -> RGBA:
    """The inverse of `_rgb_to_hsl`. Always opaque, like the app's accent."""
    if s <= 0.0:
        v = max(0, min(255, _round_half_away(lightness * 255.0)))
        return (v, v, v, 255)
    q = lightness * (1.0 + s) if lightness < 0.5 else lightness + s - lightness * s
    p = 2.0 * lightness - q
    def channel(t: float) -> int:
        t = t % 1.0
        if t < 1.0 / 6.0:
            v = p + (q - p) * 6.0 * t
        elif t < 0.5:
            v = q
        elif t < 2.0 / 3.0:
            v = p + (q - p) * (2.0 / 3.0 - t) * 6.0
        else:
            v = p
        return max(0, min(255, _round_half_away(v * 255.0)))
    return (channel(h + 1.0 / 3.0), channel(h), channel(h - 1.0 / 3.0), 255)


def theme_accent(accent: RGBA, *, dark: bool) -> RGBA:
    """theme.rs:206 `theme_accent` -- the accent as the theme actually paints it.

    Keep hue and saturation; step lightness in 1% increments toward white (dark)
    or black (light) until the colour clears its bar against the most demanding
    surface the theme draws it on: the card fill on dark, the page fill on light.
    An accent that already clears comes back untouched, which is why most of the
    palette is unchanged on light and only Waltz and Tango move on dark.

    Derived rather than read from Windows' AccentPalette, which is Windows-only
    and says nothing about the built-in palette or a custom hex. Reproduced here
    rather than baked in so the app and the mockups cannot drift: change the bar
    in theme.rs, change it above, and every scene follows.
    """
    surface = hexc("202020") if dark else hexc("FFFFFF")
    target = MIN_ACCENT_ON_SURFACE_D if dark else MIN_ACCENT_ON_SURFACE_L
    if contrast_ratio(accent, surface) >= target:
        return accent
    h, s, lightness = _rgb_to_hsl(accent)
    out = accent
    for i in range(1, 101):
        step = i * 0.01
        l2 = min(1.0, lightness + step) if dark else max(0.0, lightness - step)
        out = _hsl_to_rgb(h, s, l2)
        if contrast_ratio(out, surface) >= target:
            break
    return out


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
        """The selected sidebar row: accent over sb_bg, at the source alpha,
        through the app's own rasterizer blend.

        Exact for any accent, which the old fitted-alpha version was not -- see
        `blend_raster` and NAV_SELECTED_ALPHA_D.
        """
        alpha = NAV_SELECTED_ALPHA_D if self.name == "dark" else NAV_SELECTED_ALPHA_L
        return blend_raster(self.sb_bg, self.accent, alpha)

    def nav_locked_text(self) -> RGBA:
        """MEASURED: icon and label on a row locked by another window's test.

        See NAV_LOCKED_ALPHA -- fitted to the #636363 the app puts on screen,
        because the premultiplied colour the source states does not describe it.
        """
        return blend(self.sb_bg, self.txt_pri, NAV_LOCKED_ALPHA)


def dark(accent: RGBA = FALLBACK_ACCENT) -> Palette:
    # `accent` is the STORED colour -- what the user picked or Windows reported,
    # and what the Settings swatches show. What gets painted is the theme's
    # shade of it, exactly as `Theme::new` does it (theme.rs:206).
    accent = theme_accent(accent, dark=True)
    return Palette(
        name="dark",
        accent=accent,
        bg_pri=hexc("202020"),        # theme.rs:130  BG_PRI_D
        bg_sec=hexc("2D2D2D"),        # theme.rs:131  BG_SEC_D
        sb_bg=hexc("1C1C1C"),         # theme.rs:132  SB_BG_D
        txt_pri=WHITE,                # theme.rs:133
        txt_sec=hexc("9E9E9E"),       # theme.rs:134  TXT_SEC_D
        border=hexc("5A5A5A"),        # theme.rs:135  BORDER_D
        hover=white_alpha(22),        # theme.rs:330
        # MEASURED, and confirmed at chrome.rs:466-473: the min/max/close trio
        # sits on its own darker backing, not on the titlebar colour.
        caption_strip=hexc("121212"),
        input_bg=hexc("202020"),      # vis.extreme_bg_color = bg_pri
        content_card_bg=hexc("202020"),
        panel_fill=hexc("2D2D2D"),
        sidebar_bg=hexc("1C1C1C"),    # == sb_bg; the shared name core widgets use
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
    accent = theme_accent(accent, dark=False)
    return Palette(
        name="light",
        accent=accent,
        bg_pri=hexc("F3F3F3"),        # theme.rs:120  BG_PRI_L
        bg_sec=hexc("FFFFFF"),        # theme.rs:121  BG_SEC_L
        sb_bg=hexc("EEEEEE"),         # theme.rs:125  SB_BG_L
        txt_pri=hexc("1A1A1A"),       # theme.rs:126  TXT_PRI_L
        txt_sec=hexc("5C5C5C"),       # theme.rs:127  TXT_SEC_L
        border=hexc("BEBEBE"),        # theme.rs:128  BORDER_L
        hover=black_alpha(12),        # theme.rs:342
        caption_strip=hexc("DEDEDE"),  # chrome.rs:470  from_rgb(222,222,222)
        input_bg=hexc("F3F3F3"),
        content_card_bg=hexc("F3F3F3"),
        panel_fill=hexc("FFFFFF"),
        sidebar_bg=hexc("EEEEEE"),    # == sb_bg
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
NAV_ICON_X = 24.0                        # theme.rs NAV_ICON_X
NAV_TEXT_X = 52.0                        # theme.rs NAV_LABEL_X
# app.rs paint_nav_row -- FontId::proportional(18.0) and (15.0). This file drew
# 17 and 14, which put the labels a pixel short at every row.
NAV_ICON_SIZE = 18.0
NAV_LABEL_SIZE = 15.0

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
CARD_BORDER_W = 1.5    # theme.rs CARD_BORDER_W
CARD_TITLE_H = 22.0    # theme.rs CARD_TITLE_H -- the heading row inside a card
CARD_TITLE_GAP = 12.0  # theme.rs CARD_TITLE_GAP -- and the gap below it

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


def app_version() -> str:
    """The version the About page shows, read from the app's own Cargo.toml.

    Baked in until 1.7.1, which is exactly how the wiki came to advertise 1.6.1
    two releases later. Reading it means a version bump only has to be
    re-rendered, not re-edited.
    """
    p = app_repo() / "diskoria/Cargo.toml"
    in_package = False
    for line in p.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("["):
            in_package = stripped == "[package]"
        elif in_package and stripped.startswith("version"):
            return stripped.split("=", 1)[1].strip().strip('"')
    raise SystemExit(f"No [package] version in {p}. Set DISKORIA_REPO.")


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


def monospace_ttf() -> Path:
    """egui's built-in monospace -- the Benchmark tiles' value font.

    chrome.rs only splices Inter into the Proportional family, so
    FontFamily::Monospace is still epaint's bundled Hack. It ships inside the
    crate rather than the app, hence the registry glob; DISKORIA_MONO_TTF
    overrides, and the EGUI_VERSION copy is preferred over any other checkout.
    """
    env = os.environ.get("DISKORIA_MONO_TTF")
    if env:
        return Path(env)
    pattern = os.path.expanduser(
        "~/.cargo/registry/src/*/epaint_default_fonts-*/fonts/Hack-Regular.ttf"
    )
    hits = sorted(glob.glob(pattern))
    preferred = [h for h in hits if f"epaint_default_fonts-{EGUI_VERSION}" in h]
    if not hits:
        raise SystemExit(
            "Could not find Hack-Regular.ttf (egui's monospace).\n"
            f"Looked for: {pattern}\n"
            "Build the app once so cargo unpacks epaint_default_fonts, or set\n"
            "DISKORIA_MONO_TTF."
        )
    return Path((preferred or hits)[-1])


FONT_FILES = {
    "regular": "diskoria/fonts/Inter-Regular.ttf",
    "bold": "diskoria/fonts/Inter-Bold.ttf",
}


def font_path(kind: str) -> Path:
    if kind in ("icon", "icon_bold", "icon_fill"):
        # Bootstrap Icons ships one weight; all three roles map to it.
        return bootstrap_icons_ttf()
    if kind == "mono":
        return monospace_ttf()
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
    """The wordmark logo -- NOT drawn since 1.7.0.

    app.rs FULL_SIDEBAR_USES_APP_ICON is true, so the 240px sidebar draws
    nav_mark_path() and applogo.png is only kept wired up in case that const is
    flipped back. Registered here for the same reason.
    """
    p = app_repo() / "assets/applogo.png"
    if not p.exists():
        raise SystemExit(f"Missing logo {p}. Set DISKORIA_REPO.")
    return p


def nav_mark_path() -> Path:
    """The sidebar mark: the 512px render of the app icon.

    app.rs paint_nav_icon takes this asset for any draw over NAV_ICON_SMALL_MAX
    (64) -- the 240px sidebar draws it at 220 -- and appicon2-64.png below that,
    which is the rail and mobile-header size the wiki does not photograph.
    """
    p = app_repo() / "assets/appicon2.png"
    if not p.exists():
        raise SystemExit(f"Missing nav mark {p}. Set DISKORIA_REPO.")
    return p


def appicon_path() -> Path:
    """The About card's icon.

    A DIFFERENT artwork from the sidebar mark, deliberately: appicon2.ico is the
    simpler window/notification mark. Don't collapse the two.
    """
    p = app_repo() / "assets/appicon2.ico"
    if not p.exists():
        raise SystemExit(f"Missing app icon {p}. Set DISKORIA_REPO.")
    return p


# Hand this app's fonts, icons and images to the portable core. Importing this
# module is what registers them, which is why every entry point imports theme.
assets.use(assets.Assets(
    font_path=font_path,
    icons=ICON,
    images={
        "logo": logo_path,
        "navmark": nav_mark_path,
        "appicon": appicon_path,
    },
))
