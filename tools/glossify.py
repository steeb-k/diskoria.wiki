#!/usr/bin/env python3
"""Link glossary terms from the rest of the wiki.

    python tools/glossify.py            # annotate
    python tools/glossify.py --strip    # remove every marker
    python tools/glossify.py --check    # report what would change, touch nothing

Adds a superscript question mark after the FIRST use of each glossary term on
each page:

    a bad sector<sup><sup>[?](Glossary#bad-sector "A sector...")</sup></sup>

The link title becomes a native browser tooltip, so hovering shows the short
definition without leaving the page. GitHub renders both `<sup>` and the link
title, and no JavaScript is involved -- which is the only thing that works in a
wiki.

FIRST USE PER PAGE, not every use. Marking all 60-odd occurrences of "sector"
would make the pages unreadable; the marker is a pointer for someone who does
not know the word, and one per page is enough to serve them.

IDEMPOTENT: existing markers are stripped before new ones are added, so running
it twice changes nothing and re-running after an edit re-places the markers.

WHAT IT WILL NOT TOUCH, and why:

  blockquotes   The wiki quotes the app's own strings verbatim so pages can be
                checked against the binary. Injecting markup would break that.
  headings      They generate anchors; markup would corrupt the slugs.
  link text     Nested links do not render.
  code spans    They are literal by definition.
  tables        Kept clean; legends and control tables are dense already.
  image alt     Never rendered as prose.
  the Glossary  It links to itself for free.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / "Glossary.md"

# An existing marker, for the idempotent strip. Matches both the single-<sup>
# form used before and the nested one below, so a re-run always converges.
MARKER = re.compile(r"(?:<sup>)+\[\?\]\(Glossary#[^)]*\)(?:</sup>)+")

# Nested <sup> is the ONLY way to shrink this in a GitHub wiki. Verified against
# the live sanitizer: <small>, style="" and <font size> are all stripped, while
# a nested <sup> survives. Two levels land near 69% of body text.
#
# TWO IS THE FLOOR. A third <sup> is accepted in the source and in the raw file,
# but GitHub's renderer strips it -- verified cache-busted across three pages,
# all of which rendered at depth 2 while the raw markdown held 3. So there is no
# point carrying a third level; it is dead weight that renders identically.
#
# The underline is NOT removable. GitHub serves data-a11y-link-underlines="true"
# site-wide, so every markdown link is underlined for every reader, and the only
# override lives in GitHub's own CSS (headings) which markdown cannot reach.
# A reader who dislikes it can turn it off in their GitHub accessibility
# settings; the wiki cannot decide it for them.
OPEN, CLOSE = "<sup><sup>", "</sup></sup>"

# Proper nouns: page titles, UI labels and control names. A glossary word inside
# one of these is not a use of the word -- "Sector Read Test" is the name of a
# page, and marking the "Sector" in it teaches nobody anything. Longest first.
PROPER_NOUNS = [
    "Sector Read Test", "Sector Write Test", "Drive Health", "Benchmark",
    "Performance Chart", "Sector Map", "Test Results", "Export Log",
    "New Window", "Start Test", "Stop Test", "Temperature History",
    "Monitoring and Alerts", "Tray and Flyout", "Common Tasks", "Glossary",
    "Available Spare", "Media Errors", "Critical Warning", "Power-On Hours",
    "Power Cycles", "Data Written", "Unsafe Shutdowns", "Wear Level",
    "Reallocated Sectors", "Current Pending Sectors", "Uncorrectable Sectors",
    "UltraDMA CRC Errors", "Spin Retry Count", "Read Error Rate",
]

# Regions of a line that must never be matched inside.
MASKED = re.compile(
    r"!\[[^\]]*\]\([^)]*\)"      # images
    r"|\[[^\]]*\]\([^)]*\)"      # links
    r"|`[^`]*`"                  # code spans
    r"|<[^>]+>"                  # any inline HTML, including our own markers
    r'|"[^"]*"'                  # quoted app strings -- must stay verbatim
    r"|" + r"|".join(re.escape(n) for n in
                     sorted(PROPER_NOUNS, key=len, reverse=True))
)

# Terms whose entry heading differs from how the prose says them, or which have
# common synonyms worth catching. value -> glossary heading text.
ALIASES = {
    "s.m.a.r.t": "S.M.A.R.T.",
    "smart": "S.M.A.R.T.",
    "administrator": "Administrator (elevation, UAC)",
    "elevation": "Administrator (elevation, UAC)",
    "uac": "Administrator (elevation, UAC)",
    "endurance": "Endurance (TBW)",
    "tbw": "Endurance (TBW)",
    "predict fail": "Predict-fail",
    "system tray": "Notification area",
    "random 4k": "4K",
}

# Terms too short, too common, or too ambiguous to auto-link safely.
#   "verify"  -- ordinary English verb all over the prose
#   "random", "sequential" -- adjectives in ordinary use
#   "block"   -- collides with "bad block", "slow block" and with prose use
#   "bus"     -- rare enough in prose that the hit rate is poor
SKIP = {"Verify", "Random", "Sequential", "Block", "Bus", "Threshold",
        "Attribute", "Raw value", "Normalised value"}


def slug(heading: str) -> str:
    """GitHub's heading slug -- the same rule tools/check.py verifies against."""
    t = heading.strip().lower()
    t = re.sub(r"[^\w\s-]", "", t)
    return re.sub(r"\s+", "-", t)


def short_definition(body: str) -> str:
    """First sentence of an entry, flattened for use as a link title."""
    text = body.strip().split("\n\n")[0].replace("\n", " ")
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)   # links -> their text
    text = text.replace("`", "").replace("**", "")
    # Sentence end: a period followed by a space and a capital, or end of string.
    m = re.search(r"\.(?=\s+[A-Z(])", text)
    if m:
        text = text[: m.start() + 1]
    text = " ".join(text.split())
    # Link titles are delimited by double quotes, so they cannot contain one.
    return text.replace('"', "'")


def load_terms() -> dict[str, tuple[str, str]]:
    """{lowercase term: (anchor, short definition)} from the Glossary headings."""
    lines = GLOSSARY.read_text(encoding="utf-8").splitlines()
    terms: dict[str, tuple[str, str]] = {}
    i = 0
    while i < len(lines):
        if lines[i].startswith("### "):
            heading = lines[i][4:].strip()
            body, j = [], i + 1
            while j < len(lines) and not lines[j].startswith("#"):
                body.append(lines[j])
                j += 1
            if heading not in SKIP:
                entry = (slug(heading), short_definition("\n".join(body)))
                terms[heading.lower()] = entry
                # Plain form of a parenthesised heading: "Endurance (TBW)".
                bare = re.sub(r"\s*\([^)]*\)", "", heading).strip().lower()
                if bare and bare != heading.lower():
                    terms.setdefault(bare, entry)
            i = j
            continue
        i += 1
    for alias, heading in ALIASES.items():
        if heading.lower() in terms:
            terms.setdefault(alias, terms[heading.lower()])
    return terms


def term_pattern(term: str) -> re.Pattern:
    """Whole-word, case-insensitive, tolerating a plural and internal spacing."""
    parts = [re.escape(w) for w in term.split()]
    body = r"\s+".join(parts)
    # Optional plural on the final word: sector/sectors, box/boxes.
    return re.compile(rf"(?<![\w-]){body}(?:es|s)?(?![\w-])", re.IGNORECASE)


def annotatable_spans(line: str) -> list[tuple[int, int]]:
    """Character ranges of `line` that are safe to annotate inside."""
    spans, pos = [], 0
    for m in MASKED.finditer(line):
        if m.start() > pos:
            spans.append((pos, m.start()))
        pos = m.end()
    if pos < len(line):
        spans.append((pos, len(line)))
    return spans


def skip_line(line: str, in_fence: bool) -> bool:
    s = line.lstrip()
    return (
        in_fence
        or not s
        or s.startswith("#")        # headings
        or s.startswith(">")        # verbatim app strings
        or s.startswith("|")        # tables
        or s.startswith("<!--")     # comments
        or s.startswith("![")       # image-only lines
    )


def annotate(text: str, terms: dict[str, tuple[str, str]]) -> tuple[str, int]:
    """Return (annotated text, markers added). Longest terms match first, so
    'reallocated sector' wins over 'sector'."""
    order = sorted(terms, key=lambda t: (-len(t), t))
    used: set[str] = set()
    out, added, in_fence = [], 0, False

    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if skip_line(line, in_fence):
            out.append(line)
            continue

        for term in order:
            anchor, definition = terms[term]
            if anchor in used:
                continue
            pat, hit = term_pattern(term), None
            for a, b in annotatable_spans(line):
                m = pat.search(line, a, b)
                if m:
                    hit = m
                    break
            if not hit:
                continue
            marker = f'{OPEN}[?](Glossary#{anchor} "{definition}"){CLOSE}'
            line = line[: hit.end()] + marker + line[hit.end():]
            used.add(anchor)
            added += 1
        out.append(line)

    return "\n".join(out), added


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strip", action="store_true", help="remove all markers")
    ap.add_argument("--check", action="store_true", help="report, change nothing")
    args = ap.parse_args()

    terms = load_terms()
    print(f"{len(terms)} glossary terms (including aliases)")

    total = 0
    for path in sorted(ROOT.glob("*.md")):
        if path.name in ("Glossary.md", "_Sidebar.md"):
            continue
        raw = path.read_bytes().decode("utf-8")
        stripped = MARKER.sub("", raw)
        had = len(MARKER.findall(raw))

        if args.strip:
            new, added = stripped, 0
        else:
            new, added = annotate(stripped, terms)

        if not args.check and new != raw:
            # Keep the wiki's conventions: CRLF, pure ASCII.
            body = new.replace("\r\n", "\n").replace("\n", "\r\n")
            try:
                path.write_bytes(body.encode("ascii"))
            except UnicodeEncodeError as e:
                print(f"  !! {path.name}: non-ASCII would be written: {e}")
                return 1
        total += added
        if added or had:
            print(f"  {path.name:24} {had:3d} -> {added:3d}")

    print(f"{total} markers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
