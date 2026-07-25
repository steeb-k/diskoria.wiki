"""Colour maths.

Generic sRGB operations, no app colours. Both apps' Rust `theme.rs` implement
`tint`/`blend` exactly this way -- a per-channel lerp that truncates, because the
Rust writes `as u8`. Reproducing the truncation matters: rounding instead would
shift roughly half the blended colours by one level.
"""

from __future__ import annotations

RGBA = tuple[int, int, int, int]

WHITE: RGBA = (255, 255, 255, 255)
BLACK: RGBA = (0, 0, 0, 255)


def tint(color: RGBA, amount: float, toward: RGBA) -> RGBA:
    """Per-channel sRGB lerp, truncating (`as u8`). Alpha is carried through."""
    return (
        int(color[0] + (toward[0] - color[0]) * amount),
        int(color[1] + (toward[1] - color[1]) * amount),
        int(color[2] + (toward[2] - color[2]) * amount),
        color[3],
    )


def blend(a: RGBA, b: RGBA, t: float) -> RGBA:
    """Identical maths to `tint`, named for intent."""
    return tint(a, t, b)


def with_alpha(color: RGBA, alpha: int) -> RGBA:
    return (color[0], color[1], color[2], alpha)


def white_alpha(a: int) -> RGBA:
    return (255, 255, 255, a)


def black_alpha(a: int) -> RGBA:
    return (0, 0, 0, a)


def hexc(s: str, alpha: int = 255) -> RGBA:
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), alpha)


# ------------------------------------------------------- linear-space blending


def _to_linear(v: int) -> float:
    c = v / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _to_srgb(v: float) -> int:
    v = max(0.0, min(1.0, v))
    s = v * 12.92 if v <= 0.0031308 else 1.055 * (v ** (1 / 2.4)) - 0.055
    return int(round(s * 255))


def blend_linear(bg: RGBA, fg: RGBA, a: float) -> RGBA:
    """Composite `fg` over `bg` at `a` in LINEAR light, not sRGB.

    Use this wherever the app lays a translucent fill over a background and you
    are matching a capture. egui composites in linear space, so the naive sRGB
    lerp in `blend` gives a visibly different colour for saturated fills.

    This is not a nicety. Fitting Diskoria's selected sidebar row with an sRGB
    blend reproduced the purple accent EXACTLY and was still wrong: it missed
    blue by 2 and could not fit yellow at all (yellow needed a negative alpha,
    which no single-background sRGB blend can produce). Three accents were
    measured before the model was believed. One accent is not evidence.
    """
    return (
        _to_srgb(_to_linear(bg[0]) * (1 - a) + _to_linear(fg[0]) * a),
        _to_srgb(_to_linear(bg[1]) * (1 - a) + _to_linear(fg[1]) * a),
        _to_srgb(_to_linear(bg[2]) * (1 - a) + _to_linear(fg[2]) * a),
        255,
    )


# ------------------------------------------------------------------- contrast


def relative_luminance(c: RGBA) -> float:
    """WCAG relative luminance of an sRGB colour."""

    def lin(v: int) -> float:
        s = v / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])


def contrast_ratio(a: RGBA, b: RGBA) -> float:
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def text_on(bg: RGBA, *, light: RGBA = WHITE, dark: RGBA = BLACK) -> RGBA:
    """Whichever of `light`/`dark` reads better on `bg` -- the higher contrast.

    NOT the rule Diskoria uses; see `text_on_min`. Kept for apps that genuinely
    want max contrast.
    """
    return light if contrast_ratio(light, bg) >= contrast_ratio(dark, bg) else dark


def text_on_min(bg: RGBA, min_ratio: float = 3.0, *,
                light: RGBA = WHITE, dark: RGBA = BLACK) -> RGBA:
    """`light` unless it falls below `min_ratio` against `bg`, then `dark`.

    This is Diskoria's `theme::text_on` (MIN_ON_ACCENT_CONTRAST = 3.0, the WCAG
    AA bar for large/bold text, which is what actually sits on accent fills).

    It is deliberately NOT "pick the higher contrast": that would flip to black
    the moment white dipped below parity, losing the familiar white-on-purple
    look for accents that are still perfectly legible. The threshold keeps white
    until it stops working, then switches -- which is what fixed the reported
    bug where a white Windows accent rendered a caption white-on-white.
    """
    return light if contrast_ratio(light, bg) >= min_ratio else dark
