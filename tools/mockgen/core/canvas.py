"""A thin drawing surface that mirrors how egui paints.

egui is immediate-mode: it emits rounded rects, gradients and text runs straight
to a buffer. Reproducing that with Pillow primitives is a much closer match than
HTML would be, which matters for the things these UIs do constantly -- mosaic
gradients, 45-degree hazard stripes, multi-offset text halos and heat grids.

Everything takes logical (1x) coordinates. The canvas multiplies by `scale`, so
output is a clean high-DPI image while the code reads like the app's own metrics.

Portable: no app colours, no app metrics, no import of any theme module. Fonts,
icons and images come from `core.assets`.
"""

from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from core import assets
from core.colors import RGBA


@lru_cache(maxsize=256)
def _font_at(path: str, px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, px)


def _font(kind: str, px: int) -> ImageFont.FreeTypeFont:
    # Cached on the resolved path rather than the role, so two roles pointing at
    # one file share an entry and a re-registered Assets is picked up.
    return _font_at(str(assets.current().font_path(kind)), px)


@lru_cache(maxsize=8)
def _image_at(path: str) -> Image.Image:
    return Image.open(path).convert("RGBA")


def _image(name: str) -> Image.Image:
    return _image_at(str(assets.current().image_path(name)))


class Canvas:
    def __init__(self, w: float, h: float, scale: int = 2, bg: RGBA = (0, 0, 0, 0)):
        self.scale = scale
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (round(w * scale), round(h * scale)), bg)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # ------------------------------------------------------------- geometry

    def s(self, v: float) -> float:
        return v * self.scale

    def _box(self, box) -> tuple[float, float, float, float]:
        x0, y0, x1, y1 = box
        return (self.s(x0), self.s(y0), self.s(x1) - 1, self.s(y1) - 1)

    # ---------------------------------------------------------------- fills

    @staticmethod
    def _translucent(*colors) -> bool:
        return any(c is not None and len(c) > 3 and c[3] < 255 for c in colors)

    def _layer(self) -> "Canvas":
        return Canvas(self.w, self.h, self.scale)

    def rect(
        self,
        box,
        fill: RGBA | None = None,
        radius: float = 0.0,
        corners: tuple[bool, bool, bool, bool] | None = None,
        outline: RGBA | None = None,
        width: float = 1.0,
    ) -> None:
        """Rounded rect. `corners` is (nw, ne, se, sw), matching egui's Rounding
        (renamed CornerRadius in egui 0.31; same order)."""
        if self._translucent(fill, outline):
            # ImageDraw will not alpha-blend a fill for us, so draw the shape on
            # its own layer at full opacity and composite it at the right alpha.
            lay = self._layer()
            solid_fill = (fill[0], fill[1], fill[2], 255) if fill else None
            solid_out = (outline[0], outline[1], outline[2], 255) if outline else None
            lay.rect(box, fill=solid_fill, radius=radius, corners=corners,
                     outline=solid_out, width=width)
            alpha = (fill or outline)[3]
            lay.img.putalpha(
                lay.img.getchannel("A").point(lambda v: round(v * alpha / 255))
            )
            self.img.alpha_composite(lay.img)
            return
        b = self._box(box)
        r = self.s(radius)
        if r <= 0:
            self.d.rectangle(b, fill=fill, outline=outline, width=max(1, round(self.s(width))))
            return
        self.d.rounded_rectangle(
            b,
            radius=r,
            fill=fill,
            outline=outline,
            width=max(1, round(self.s(width))),
            corners=corners if corners else (True, True, True, True),
        )

    def circle(self, center, radius: float, fill: RGBA | None = None,
               outline: RGBA | None = None, width: float = 1.0) -> None:
        cx, cy = self.s(center[0]), self.s(center[1])
        r = self.s(radius)
        self.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill,
                       outline=outline, width=max(1, round(self.s(width))))

    def line(self, a, b, fill: RGBA, width: float = 1.0) -> None:
        self.d.line(
            (self.s(a[0]), self.s(a[1]), self.s(b[0]), self.s(b[1])),
            fill=fill, width=max(1, round(self.s(width))),
        )

    def vgradient(self, box, top: RGBA, bottom: RGBA) -> None:
        """Vertical two-stop gradient, drawn a scanline at a time."""
        x0, y0, x1, y1 = box
        px0, py0 = round(self.s(x0)), round(self.s(y0))
        px1, py1 = round(self.s(x1)), round(self.s(y1))
        span = max(1, py1 - py0 - 1)
        for i, y in enumerate(range(py0, py1)):
            t = i / span
            c = (
                round(top[0] + (bottom[0] - top[0]) * t),
                round(top[1] + (bottom[1] - top[1]) * t),
                round(top[2] + (bottom[2] - top[2]) * t),
                255,
            )
            self.d.line((px0, y, px1 - 1, y), fill=c)

    def stripes(self, box, base: RGBA, stripe: RGBA, stripe_w: float,
                clip_radius: float = 0.0,
                corners: tuple[bool, bool, bool, bool] | None = None) -> None:
        """45-degree hazard bars, each bar's BOTTOM shifted right of its top.

        One bar's horizontal run equals `stripe_w` and the gap equals `stripe_w`,
        so the period is 2 * stripe_w.

        The lean direction is MEASURED off a real capture: the stripe boundary
        moves right as y increases, on both the action bar (period 44, +44 per
        44px of height) and the dialog tape (+33 per 32px), i.e. a true 45
        degrees. An earlier version leaned the other way and was wrong in three
        places at once, because all three come from this one helper.
        """
        x0, y0, x1, y1 = box
        layer = Canvas(self.w, self.h, self.scale)
        layer.rect(box, fill=base)
        h = y1 - y0
        x = x0 - h - stripe_w * 2
        while x < x1 + h:
            layer.d.polygon(
                [
                    (layer.s(x), layer.s(y0)),
                    (layer.s(x + stripe_w), layer.s(y0)),
                    (layer.s(x + stripe_w + h), layer.s(y1)),
                    (layer.s(x + h), layer.s(y1)),
                ],
                fill=stripe,
            )
            x += stripe_w * 2
        self.paste_clipped(layer.img, box, clip_radius, corners)

    def sheen(self, box, alpha: int) -> None:
        """Black-to-transparent top wash."""
        x0, y0, x1, y1 = box
        py0, py1 = round(self.s(y0)), round(self.s(y1))
        span = max(1, py1 - py0 - 1)
        for i, y in enumerate(range(py0, py1)):
            a = round(alpha * (1.0 - i / span))
            if a > 0:
                self.d.line((round(self.s(x0)), y, round(self.s(x1)) - 1, y),
                            fill=(0, 0, 0, a))

    def paste_clipped(self, src: Image.Image, box, radius: float = 0.0,
                      corners: tuple[bool, bool, bool, bool] | None = None) -> None:
        """Alpha-composite `src` but only inside `box`, optionally rounded.

        Must composite rather than paste: a paste would carry src's transparent
        pixels over the top of what is already there, knocking holes in it.
        """
        mask = Image.new("L", self.img.size, 0)
        md = ImageDraw.Draw(mask)
        b = self._box(box)
        if radius > 0:
            md.rounded_rectangle(b, radius=self.s(radius), fill=255,
                                 corners=corners if corners else (True,) * 4)
        else:
            md.rectangle(b, fill=255)
        clipped = src.copy()
        clipped.putalpha(
            Image.composite(src.getchannel("A"), Image.new("L", src.size, 0), mask)
        )
        self.img.alpha_composite(clipped)

    # ----------------------------------------------------------------- text

    def font(self, kind: str, size: float) -> ImageFont.FreeTypeFont:
        return _font(kind, max(1, round(self.s(size))))

    def text(self, xy, s: str, kind: str = "regular", size: float = 14.0,
             fill: RGBA = (255, 255, 255, 255), anchor: str = "la") -> None:
        self.d.text((self.s(xy[0]), self.s(xy[1])), s,
                    font=self.font(kind, size), fill=fill, anchor=anchor)

    def text_halo(self, xy, s: str, kind: str, size: float, fill: RGBA,
                  halo: RGBA, anchor: str = "la",
                  offsets=((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 2))) -> None:
        """The label is stamped once per offset, then once on top."""
        f = self.font(kind, size)
        for dx, dy in offsets:
            self.d.text((self.s(xy[0] + dx), self.s(xy[1] + dy)), s,
                        font=f, fill=halo, anchor=anchor)
        self.d.text((self.s(xy[0]), self.s(xy[1])), s, font=f, fill=fill, anchor=anchor)

    def measure(self, s: str, kind: str = "regular", size: float = 14.0) -> float:
        """Advance width in logical px."""
        return self.d.textlength(s, font=self.font(kind, size)) / self.scale

    def fit(self, s: str, kind: str, size: float, max_w: float) -> str:
        """Truncate with an ellipsis, as egui's TextWrapping does."""
        if max_w <= 0:
            return ""
        if self.measure(s, kind, size) <= max_w:
            return s
        ell = "..."
        if self.measure(ell, kind, size) > max_w:
            return ""
        lo, hi = 0, len(s)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.measure(s[:mid] + ell, kind, size) <= max_w:
                lo = mid
            else:
                hi = mid - 1
        return s[:lo] + ell if lo else ""

    def text_fit(self, xy, s: str, kind: str, size: float, fill: RGBA,
                 max_w: float, anchor: str = "la") -> None:
        t = self.fit(s, kind, size, max_w)
        if t:
            self.text(xy, t, kind, size, fill, anchor=anchor)

    def text_clip(self, xy, s: str, kind: str, size: float, fill: RGBA,
                  clip, anchor: str = "la") -> None:
        """Draw text hard-clipped to `clip`, cutting mid-glyph.

        The app does exactly this in a narrow partition segment -- "EFI System"
        becomes "EFI S" with the S sliced, not ellipsized.
        """
        if self.measure(s, kind, size) <= (clip[2] - clip[0]):
            self.text(xy, s, kind, size, fill, anchor=anchor)
            return
        lay = self._layer()
        lay.text(xy, s, kind, size, fill, anchor=anchor)
        self.paste_clipped(lay.img, clip)

    def icon_label(self, xy, icon: str, label: str, icon_size: float,
                   label_size: float, fill: RGBA, icon_kind: str = "icon",
                   label_kind: str = "regular", gap: float = 8.0,
                   anchor_y: str = "m") -> float:
        """Glyph then label, a fixed gap between, both centred on the same line."""
        glyph = assets.current().icon(icon)
        x = xy[0]
        self.text((x, xy[1]), glyph, icon_kind, icon_size, fill,
                  anchor="l" + anchor_y)
        x += self.measure(glyph, icon_kind, icon_size) + gap
        self.text((x, xy[1]), label, label_kind, label_size, fill, anchor="l" + anchor_y)
        return x + self.measure(label, label_kind, label_size)

    def spotlight(self, boxes, *, dim: int = 165, radius: float = 12.0,
                  ring: RGBA | None = None, ring_width: float = 2.0) -> None:
        """Darken everything except `boxes`, which keep a rounded ring.

        For documentation shots of one control on a busy page: the reader should
        not have to guess which part the surrounding prose is about.

        Two rules learned by getting them wrong: box the whole row or block
        rather than a single column (a column-tight box clips the very labels it
        is meant to explain), and more than one box is allowed -- ringing a
        button AND the status line it changes puts cause and effect in one shot.
        """
        mask = Image.new("L", self.img.size, dim)
        md = ImageDraw.Draw(mask)
        for b in boxes:
            md.rounded_rectangle(self._box(b), radius=self.s(radius), fill=0)
        shade = Image.new("RGBA", self.img.size, (0, 0, 0, 255))
        shade.putalpha(mask)
        self.img.alpha_composite(shade)
        if ring:
            for b in boxes:
                self.rect(b, outline=ring, width=ring_width, radius=radius)

    # ---------------------------------------------------------------- images

    def image(self, name: str, box, tint_color: RGBA | None = None) -> None:
        """Draw a registered image into `box`, optionally multiplied by a colour.

        The multiply is how an app tints a monochrome mark by the accent colour.
        """
        x0, y0, x1, y1 = box
        w, h = round(self.s(x1 - x0)), round(self.s(y1 - y0))
        src = _image(name).resize((w, h), Image.LANCZOS)
        if tint_color is not None:
            r, g, b, a = src.split()
            def mul(ch, f):
                return ch.point(lambda v: round(v * f))
            src = Image.merge("RGBA", (
                mul(r, tint_color[0] / 255.0),
                mul(g, tint_color[1] / 255.0),
                mul(b, tint_color[2] / 255.0),
                a,
            ))
        self.img.alpha_composite(src, (round(self.s(x0)), round(self.s(y0))))

    def logo(self, box, tint_color: RGBA) -> None:
        """Back-compat alias for the image registered as "logo"."""
        self.image("logo", box, tint_color)

    # ---------------------------------------------------------------- output

    def save(self, path) -> None:
        self.img.convert("RGB").save(path, optimize=True)


def rounded_shadow(size, box, radius: float, scale: int,
                   blur: float = 18.0, alpha: int = 110) -> Image.Image:
    """A soft drop shadow, standing in for the DWM shadow around the window."""
    from PIL import ImageFilter

    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = [v * scale for v in box]
    d.rounded_rectangle((x0, y0 + 4 * scale, x1, y1 + 6 * scale),
                        radius=radius * scale, fill=(0, 0, 0, alpha))
    return img.filter(ImageFilter.GaussianBlur(blur * scale / 3.0))


def ceil_div(a: float, b: float) -> int:
    return int(math.ceil(a / b))
