"""Portable mockgen core.

Nothing in this package may import an app's `theme` module, and nothing in it
may hardcode a colour that came from an app. Apps pass a palette in and register
their fonts and icons through `core.assets`.

That rule is what makes the package copyable between wiki checkouts. Anything
measured off a real capture of a specific app belongs in that app's `theme.py`
with a MEASURED comment, never here.

The VERSION file beside this one is bumped on any change to core/; each wiki
carries its own copy and `core/sync_core.py` diffs and copies between checkouts.
"""

from pathlib import Path

VERSION = (Path(__file__).resolve().parent / "VERSION").read_text().strip()
