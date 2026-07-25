#!/usr/bin/env python3
"""Render the wiki's screenshots.

    python render.py --list
    python render.py sector-read-heatmap
    python render.py --all
    python render.py --gif --all

Output goes to images/<page>/<scene>.png relative to the wiki root. The wiki
publishes DARK images only; --theme light still works but nothing ships from it.

The renderer itself lives in core/ and knows nothing about this app; everything
Diskoria-specific is in the RenderConfig below.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import theme  # noqa: E402  -- importing registers this app's assets with core
from core.render import RenderConfig, main  # noqa: E402

WIKI_ROOT = HERE.parents[1]

CONFIG = RenderConfig(
    # Full-bleed: unlike Simulacra there is no shadow margin, because Diskoria's
    # window is what a reader sees maximised.
    frame=(theme.WINDOW_W, theme.WINDOW_H),
    palettes=theme.PALETTES,
    scenes_pkg="scenes",
    wiki_root=WIKI_ROOT,
)


if __name__ == "__main__":
    raise SystemExit(main(CONFIG))
