"""Scene discovery and the render CLI.

Portable: the app supplies its own frame size, palettes and scene package
through a `RenderConfig`; nothing here knows which app it is rendering.

A wiki's own `render.py` is a four-line shim:

    from core.render import RenderConfig, main
    import theme
    raise SystemExit(main(RenderConfig(
        frame=(theme.WINDOW_W + M * 2, theme.WINDOW_H + M * 2),
        palettes=theme.PALETTES, scenes_pkg="scenes", wiki_root=WIKI_ROOT,
    )))

Rendering is deterministic: nothing here reads the clock or a random source, so
re-running produces identical files and the wiki's git history stays meaningful.
"""

from __future__ import annotations

import argparse
import importlib
import pkgutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from core.canvas import Canvas


@dataclass
class RenderConfig:
    """Everything about the app that the renderer needs."""

    # Full canvas size in logical px, including any margin left for a shadow.
    frame: tuple[float, float]
    # {"dark": () -> Palette, "light": () -> Palette}
    palettes: dict[str, Callable[[], object]]
    # Import path of the package holding the scene modules.
    scenes_pkg: str
    # Wiki root; images land in <root>/images/<page>/.
    wiki_root: Path
    # GIF quantisation. 128 colours keeps a full-window animation near ~1 MB;
    # the wiki wants to stay well under GitHub's per-file comfort zone.
    gif_colors: int = 128


def load_scenes(cfg: RenderConfig, attr: str = "SCENES") -> dict[str, tuple[str, Callable]]:
    """Collect SCENES (or ANIMATIONS) from every module in the scenes package."""
    out: dict[str, tuple[str, Callable]] = {}
    pkg = importlib.import_module(cfg.scenes_pkg)
    pkg_dir = Path(pkg.__file__).resolve().parent
    for mod in pkgutil.iter_modules([str(pkg_dir)]):
        m = importlib.import_module(f"{cfg.scenes_pkg}.{mod.name}")
        for name, fn in getattr(m, attr, {}).items():
            out[name] = (mod.name, fn)
    return out


def _suffix(theme_name: str) -> str:
    return "" if theme_name == "dark" else f"-{theme_name}"


def render_gif(cfg: RenderConfig, name: str, page: str, fn, theme_name: str,
               out_root: Path) -> Path:
    """Animated GIF. Pillow encodes these directly -- no ffmpeg needed, and a
    GIF carries no audio track, which is what the wiki wants."""
    palette = cfg.palettes[theme_name]()
    frames = fn(palette)
    imgs, durations = [], []
    for c, ms in frames:
        imgs.append(c.img.convert("RGB").quantize(colors=cfg.gif_colors, method=2))
        durations.append(ms)
    out_dir = out_root / "images" / page
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}{_suffix(theme_name)}.gif"
    imgs[0].save(path, save_all=True, append_images=imgs[1:],
                 duration=durations, loop=0, optimize=True, disposal=2)
    return path


def render(cfg: RenderConfig, name: str, page: str, fn, theme_name: str,
           scale: int, out_root: Path) -> Path:
    palette = cfg.palettes[theme_name]()
    c = Canvas(cfg.frame[0], cfg.frame[1], scale=scale)
    box = fn(c, palette)
    if isinstance(box, tuple) and len(box) == 4:
        # A scene may return a logical crop box -- used by comparison strips that
        # are not a whole window.
        c.img = c.img.crop(tuple(round(c.s(v)) for v in box))
    out_dir = out_root / "images" / page
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}{_suffix(theme_name)}.png"
    c.save(path)
    return path


def main(cfg: RenderConfig, argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scenes", nargs="*", help="scene names to render")
    ap.add_argument("--all", action="store_true", help="render every scene")
    ap.add_argument("--gif", action="store_true",
                    help="render animations instead of stills")
    ap.add_argument("--list", action="store_true", help="list known scenes")
    ap.add_argument("--theme", default="dark", choices=["dark", "light", "both"])
    ap.add_argument("--scale", type=int, default=2,
                    help="pixel scale; 2 gives a high-DPI-looking capture")
    ap.add_argument("--out", default=str(cfg.wiki_root), help="wiki root")
    args = ap.parse_args(argv)

    scenes = load_scenes(cfg, "ANIMATIONS" if args.gif else "SCENES")

    if args.list:
        stills = load_scenes(cfg)
        anims = load_scenes(cfg, "ANIMATIONS")
        for name in sorted(stills):
            print(f"still  {stills[name][0]:12} {name}")
        for name in sorted(anims):
            print(f"anim   {anims[name][0]:12} {name}")
        return 0

    wanted = sorted(scenes) if args.all else args.scenes
    if not wanted:
        ap.error("name at least one scene, or pass --all")

    themes = ["dark", "light"] if args.theme == "both" else [args.theme]
    out_root = Path(args.out)

    for name in wanted:
        if name not in scenes:
            print(f"unknown scene: {name}", file=sys.stderr)
            return 1
        page, fn = scenes[name]
        for t in themes:
            if args.gif:
                path = render_gif(cfg, name, page, fn, t, out_root)
            else:
                path = render(cfg, name, page, fn, t, args.scale, out_root)
            size = path.stat().st_size / 1024
            print(f"wrote {path.relative_to(out_root)}  ({size:.0f} KB)")
    return 0
