#!/usr/bin/env python3
"""Wiki consistency check.

    python tools/check.py

Verifies, across every top-level .md page:
  - every image reference points at a file that exists
  - every internal [text](Page) link resolves to a real page
  - no page is orphaned from _Sidebar.md
  - files are CRLF and pure ASCII, matching the wiki's existing convention
  - reports how many TODO stubs remain per page, as a progress readout

Exits non-zero if anything is actually broken. Missing images for pages still
being written are reported but not treated as failures.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

IMG = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
TODO = re.compile(r"<!--\s*TODO")


def main() -> int:
    pages = sorted(p for p in ROOT.glob("*.md"))
    names = {p.stem for p in pages}
    sidebar = (ROOT / "_Sidebar.md")
    sidebar_text = sidebar.read_text(encoding="utf-8") if sidebar.exists() else ""

    broken_links, missing_imgs, encoding_problems, orphans = [], [], [], []
    broken_anchors = []
    rows = []

    def slug(heading: str) -> str:
        """GitHub's heading slug: lowercase, punctuation dropped, spaces to -."""
        t = heading.strip().lower()
        t = re.sub(r"[^\w\s-]", "", t)
        return re.sub(r"\s+", "-", t)

    anchors = {}
    for q in pages:
        text = q.read_text(encoding="utf-8")
        anchors[q.stem] = {slug(m) for m in
                           re.findall(r"^#{1,6}\s+(.+?)\s*$", text, re.M)}

    for p in pages:
        raw = p.read_bytes()
        text = raw.decode("utf-8")

        if b"\r\n" not in raw and b"\n" in raw:
            encoding_problems.append((p.name, "not CRLF"))
        if any(b > 127 for b in raw):
            encoding_problems.append((p.name, "non-ASCII bytes"))

        imgs = IMG.findall(text)
        for ref in imgs:
            if not (ROOT / ref).exists():
                missing_imgs.append((p.name, ref))

        for ref in LINK.findall(text):
            # Strip an optional link title: [text](Target#frag "tooltip").
            # Glossary markers use titles to give a native hover tooltip, and
            # without this the title would be read as part of the anchor.
            ref = re.sub(r'\s+"[^"]*"$', "", ref).strip()
            if ref in imgs or ref.startswith(("http://", "https://", "#")):
                continue
            target, _, frag = ref.partition("#")
            if target and target not in names:
                broken_links.append((p.name, ref))
            elif frag:
                page_key = target or p.stem
                if frag not in anchors.get(page_key, set()):
                    broken_anchors.append((p.name, ref))

        if p.stem not in ("Home", "_Sidebar") and p.stem not in sidebar_text:
            orphans.append(p.name)

        todos = len(TODO.findall(text))
        rows.append((p.stem, len(imgs), sum(1 for r in imgs
                                            if (ROOT / r).exists()), todos))

    print(f"{'page':24} {'images':>8} {'present':>8} {'TODOs':>7}  state")
    print("-" * 64)
    for name, n_img, n_ok, todos in rows:
        state = "written" if todos == 0 else "skeleton"
        print(f"{name:24} {n_img:8} {n_ok:8} {todos:7}  {state}")

    def report(title, items, fatal):
        if not items:
            return 0
        print(f"\n{title} ({len(items)}):")
        for a in items:
            print("  ", *a if isinstance(a, tuple) else (a,))
        return len(items) if fatal else 0

    bad = 0
    bad += report("BROKEN internal links", broken_links, True)
    bad += report("BROKEN anchors (heading fragments)", broken_anchors, True)
    bad += report("ENCODING problems", encoding_problems, True)
    bad += report("ORPHANED from _Sidebar.md", orphans, True)
    report("Images not yet rendered (expected while pages are stubs)",
           missing_imgs, False)

    print("\nOK" if bad == 0 else f"\n{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
