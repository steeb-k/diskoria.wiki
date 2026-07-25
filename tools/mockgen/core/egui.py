"""egui's own defaults, and the widgets that are egui's rather than an app's.

Two apps drawn by this toolkit sit on different egui versions (Simulacra 0.29,
Diskoria 0.31), so the defaults are keyed by version rather than assumed.

VERIFIED, not assumed: `Color32::` constants and the spacing values in egui's
`style.rs` are byte-identical between 0.29.1 and 0.31.1. The only changes across
that span are naming and typing -- `Rounding` became `CornerRadius`, and radii,
shadow offsets and blur went from f32 to integers. So the two tables below hold
the same numbers today. They are still kept separate: the next version bump is
exactly when that stops being true, and a shared table would hide it.

    grep -o "Color32::[a-zA-Z_]*([0-9, ]*)" style.rs | sort | uniq -c

is how that was checked; re-run it against a new crate version before adding a
table for it.

Nothing here reads an app's theme. Widgets take a palette object, duck-typed on
the field names in the shared vocabulary (accent, input_bg, subtle_text,
icon_color, weak_text, danger, name).
"""

from __future__ import annotations

from dataclasses import dataclass

from core import assets
from core.canvas import Canvas
from core.colors import RGBA, WHITE, blend


def gray(v: int) -> RGBA:
    """egui's `Color32::from_gray`."""
    return (v, v, v, 255)


@dataclass(frozen=True)
class WidgetState:
    """One row of egui's `Widgets` table."""

    weak_bg_fill: RGBA   # button background
    bg_fill: RGBA        # checkbox background
    fg_stroke: RGBA      # text / icon colour
    corner_radius: float


@dataclass(frozen=True)
class Defaults:
    """The subset of egui's `Visuals` these mockups actually paint."""

    noninteractive: WidgetState
    inactive: WidgetState
    hovered: WidgetState
    active: WidgetState
    item_spacing: tuple[float, float]
    button_padding: tuple[float, float]
    interact_size: tuple[float, float]


def _dark() -> Defaults:
    return Defaults(
        noninteractive=WidgetState(gray(27), gray(27), gray(140), 2.0),
        inactive=WidgetState(gray(60), gray(60), gray(180), 2.0),
        hovered=WidgetState(gray(70), gray(70), gray(240), 3.0),
        active=WidgetState(gray(55), gray(55), WHITE, 2.0),
        item_spacing=(8.0, 3.0),
        button_padding=(4.0, 1.0),
        interact_size=(40.0, 18.0),
    )


def _light() -> Defaults:
    return Defaults(
        noninteractive=WidgetState(gray(248), gray(248), gray(80), 2.0),
        inactive=WidgetState(gray(230), gray(230), gray(60), 2.0),
        hovered=WidgetState(gray(220), gray(220), (0, 0, 0, 255), 3.0),
        active=WidgetState(gray(165), gray(165), (0, 0, 0, 255), 2.0),
        item_spacing=(8.0, 3.0),
        button_padding=(4.0, 1.0),
        interact_size=(40.0, 18.0),
    )


# {egui version: {theme name: Defaults}}
VERSIONS: dict[str, dict[str, Defaults]] = {
    "0.29": {"dark": _dark(), "light": _light()},
    "0.31": {"dark": _dark(), "light": _light()},
}


def defaults(version: str, theme_name: str) -> Defaults:
    try:
        return VERSIONS[version][theme_name]
    except KeyError:
        raise KeyError(
            f"no egui defaults for version {version!r} theme {theme_name!r}; "
            f"known versions: {sorted(VERSIONS)}. Verify a new version's "
            f"style.rs against the existing table before adding it."
        ) from None


# ------------------------------------------------------------------ widgets
#
# These paint egui's own look. An app that restyles a control past recognition
# should draw it in its own widgets.py instead of bending a keyword argument
# here until it fits.


def button_fill(p, version: str = "0.29") -> RGBA:
    return defaults(version, p.name).inactive.weak_bg_fill


def button_text(p, version: str = "0.29") -> RGBA:
    return defaults(version, p.name).inactive.fg_stroke


def button(c: Canvas, p, box, label: str, icon: str | None = None, *,
           fill: RGBA | None = None, fg: RGBA | None = None,
           size: float = 16.0, radius: float = 2.0, gap: float = 8.0,
           icon_kind: str = "icon", version: str = "0.29") -> None:
    """A `Button`: weak_bg_fill, 2px corner radius, label centred."""
    x0, y0, x1, y1 = box
    c.rect(box, fill=fill or button_fill(p, version), radius=radius)
    mid = (y0 + y1) / 2.0
    fg = fg or button_text(p, version)
    if icon:
        glyph = assets.current().icon(icon)
        iw = c.measure(glyph, icon_kind, size)
        lw = c.measure(label, "regular", size)
        tx = (x0 + x1) / 2.0 - (iw + gap + lw) / 2.0
        c.text((tx, mid), glyph, icon_kind, size, fg, anchor="lm")
        c.text((tx + iw + gap, mid), label, "regular", size, fg, anchor="lm")
    else:
        c.text(((x0 + x1) / 2.0, mid), label, "regular", size, fg, anchor="mm")


def checkbox(c: Canvas, p, center, state: str = "off", size: float = 22.0, *,
             radius: float = 4.0, glyph_size: float = 16.0,
             on_fill: RGBA | None = None, tick: RGBA = WHITE,
             icon_kind: str = "icon",
             icons: tuple[str, str] = ("CHECK", "MINUS")) -> None:
    """A checkbox. `state` is "off" | "on" | "mixed" (the tri-state a parent row
    shows when only some of its children are selected)."""
    cx, cy = center
    h = size / 2.0
    box = (cx - h, cy - h, cx + h, cy + h)
    if state == "off":
        c.rect(box, outline=p.subtle_text, width=1.5, radius=radius)
    else:
        c.rect(box, fill=on_fill or p.accent, radius=radius)
        name = icons[0] if state == "on" else icons[1]
        c.text((cx, cy), assets.current().icon(name), icon_kind, glyph_size,
               tick, anchor="mm")


def text_field(c: Canvas, p, box, value: str = "", hint: str = "", *,
               required_empty: bool = False, size: float = 16.0,
               radius: float = 2.0, pad_x: float = 8.0,
               invalid_blend: float = 0.22) -> None:
    """A `TextEdit`: extreme_bg_color fill, 2px radius, hint text when empty.

    `required_empty` tints the fill toward danger, which is how both apps mark a
    field that must be filled before the action arms.
    """
    x0, y0, x1, y1 = box
    fill = blend(p.input_bg, p.danger, invalid_blend) if required_empty else p.input_bg
    c.rect(box, fill=fill, radius=radius)
    mid = (y0 + y1) / 2.0
    if value:
        c.text((x0 + pad_x, mid), value, "regular", size, p.icon_color, anchor="lm")
    elif hint:
        c.text((x0 + pad_x, mid), hint, "regular", size, p.weak_text, anchor="lm")


def slider(c: Canvas, p, box, fraction: float, *, track: RGBA | None = None,
           fill: RGBA | None = None, knob_d: float = 28.0,
           knob_fill: RGBA | None = None) -> float:
    """A `Slider`: track, filled portion, and a round knob at the junction.

    Returns the knob's centre x, so a caller can hang a value box off it.
    """
    x0, y0, x1, y1 = box
    mid = (y0 + y1) / 2.0
    h = y1 - y0
    c.rect(box, fill=track or p.input_bg, radius=h / 2.0)
    t = max(0.0, min(1.0, fraction))
    kx = x0 + (x1 - x0) * t
    if kx > x0 + 1:
        c.rect((x0, y0, kx, y1), fill=fill or p.accent, radius=h / 2.0)
    c.circle((kx, mid), knob_d / 2.0, fill=knob_fill or p.icon_color)
    return kx


def segmented(c: Canvas, p, box, labels: list[str], selected: str, *,
              radius: float | None = None, thumb_radius: float = 12.0,
              thumb_inset: float = 2.0, size: float = 12.0,
              track: RGBA | None = None, thumb: RGBA | None = None,
              on_text: RGBA | None = None, off_text: RGBA | None = None,
              dimmed: bool = False, dim_alpha: int = 90) -> None:
    """A segmented control: one track, equal segments, a filled thumb.

    Confirmed against a real capture: the thumb is accent-filled with contrasting
    text, not a neutral card colour.
    """
    from core.colors import text_on, with_alpha

    x0, y0, x1, y1 = box
    h = y1 - y0
    c.rect(box, fill=track or p.segment_track_bg,
           radius=h / 2.0 if radius is None else radius)
    seg_w = (x1 - x0) / max(1, len(labels))
    accent = thumb or p.accent
    for i, lab in enumerate(labels):
        sx = x0 + seg_w * i
        on = lab == selected
        if on:
            c.rect((sx + thumb_inset, y0 + thumb_inset,
                    sx + seg_w - thumb_inset, y1 - thumb_inset),
                   fill=with_alpha(accent, dim_alpha) if dimmed else accent,
                   radius=thumb_radius)
        fg = (on_text or text_on(accent)) if on else (off_text or p.subtle_text)
        c.text((sx + seg_w / 2.0, (y0 + y1) / 2.0), lab,
               "bold" if on else "regular", size, fg, anchor="mm")
