"""The seam between portable core and an app's files.

`core/` must never import an app's `theme` module, but it does need that app's
fonts, icon codepoints and images. So the dependency is inverted: the app builds
an `Assets` and registers it, and core asks for what it needs by role
("regular", "bold", "icon") rather than by path.

An app's theme module registers itself at import time:

    core.assets.use(core.assets.Assets(
        font_path=font_path,          # (kind) -> Path
        icons=ICON,                   # {name: codepoint}
        images={"logo": logo_path},   # (name) -> Path, resolved lazily
    ))

Font *roles* are the shared vocabulary. Every app is expected to provide
"regular" and "bold"; "extrabold", "icon", "icon_fill", "icon_bold" and
"caption" are used where an app has them. Simulacra has an Inter ExtraBold and
Phosphor in three weights; Diskoria has Inter in two weights and one Bootstrap
Icons face. Core asks; a missing role is the app's error to report, with a
message that says how to fix it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable


class Assets:
    def __init__(
        self,
        font_path: Callable[[str], Path],
        icons: dict[str, str] | None = None,
        images: dict[str, Callable[[], Path]] | None = None,
    ) -> None:
        self._font_path = font_path
        self._icons = icons or {}
        self._images = images or {}

    def font_path(self, kind: str) -> Path:
        return self._font_path(kind)

    def icon(self, name: str) -> str:
        """Codepoint for a named icon. KeyError names the app, not core."""
        try:
            return self._icons[name]
        except KeyError:
            raise KeyError(
                f"icon {name!r} is not in this app's ICON map "
                f"(have {len(self._icons)}: add it to theme.py)"
            ) from None

    def image_path(self, name: str) -> Path:
        try:
            return self._images[name]()
        except KeyError:
            raise KeyError(
                f"image {name!r} is not registered; "
                f"add it to the images= dict in theme.py"
            ) from None


_current: Assets | None = None


def use(a: Assets) -> None:
    global _current
    _current = a


def current() -> Assets:
    if _current is None:
        raise RuntimeError(
            "No assets registered. The app's theme module must call "
            "core.assets.use(...) at import time -- importing theme is what "
            "does it, so a scene that reaches core without importing theme "
            "first will land here."
        )
    return _current
