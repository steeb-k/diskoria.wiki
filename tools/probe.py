"""Pixel run-scans over Diskoria reference captures.

SCAN, DON'T SQUINT. Three times during the Simulacra work a confident visual
read was overturned by a scan, including one case where a "correction" made
things worse. Single-point sampling is only slightly better -- it still requires
guessing where the thing is. Colour-RUN scans locate an element instead.

    python probe.py runs   <png> --row 400
    python probe.py runs   <png> --col 120
    python probe.py at     <png> X Y
    python probe.py edges  <png> --row 400    # boundaries only, with widths
    python probe.py find   <png> RRGGBB       # bounding box of a colour
    python probe.py census <png>              # most common colours
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter

from PIL import Image


def hexs(px) -> str:
    return "%02X%02X%02X" % (px[0], px[1], px[2])


def load(path: str) -> Image.Image:
    return Image.open(path).convert("RGB")


def scan_line(im: Image.Image, row: int | None, col: int | None):
    """Yield (start, end_exclusive, colour) runs along a row or column."""
    w, h = im.size
    if row is not None:
        px = [im.getpixel((x, row)) for x in range(w)]
    else:
        px = [im.getpixel((col, y)) for y in range(h)]
    start = 0
    for i in range(1, len(px) + 1):
        if i == len(px) or px[i] != px[start]:
            yield start, i, px[start]
            start = i


def cmd_runs(args) -> int:
    im = load(args.png)
    axis = "x" if args.row is not None else "y"
    for a, b, c in scan_line(im, args.row, args.col):
        if b - a < args.min:
            continue
        print(f"{axis} {a:5d}..{b:<5d} len {b - a:5d}  #{hexs(c)}")
    return 0


def cmd_edges(args) -> int:
    """Only the transitions, which is usually what a metric question is about."""
    im = load(args.png)
    runs = [r for r in scan_line(im, args.row, args.col) if r[1] - r[0] >= args.min]
    prev = None
    for a, b, c in runs:
        if prev is not None:
            print(f"  edge at {a:5d}   #{hexs(prev)} -> #{hexs(c)}"
                  f"   (prev run {a - prev_a} wide)")
        prev, prev_a = c, a
    return 0


def cmd_at(args) -> int:
    im = load(args.png)
    print(f"({args.x}, {args.y}) = #{hexs(im.getpixel((args.x, args.y)))}")
    return 0


def cmd_find(args) -> int:
    """Bounding box of an exact colour -- locates a fill without guessing."""
    im = load(args.png)
    target = tuple(int(args.color[i:i + 2], 16) for i in (0, 2, 4))
    w, h = im.size
    xs, ys, n = [], [], 0
    for y in range(h):
        for x in range(w):
            if im.getpixel((x, y)) == target:
                xs.append(x)
                ys.append(y)
                n += 1
    if not n:
        print(f"#{args.color.upper()} not present")
        return 1
    print(f"#{args.color.upper()}  {n} px  "
          f"x {min(xs)}..{max(xs)} (w {max(xs) - min(xs) + 1})  "
          f"y {min(ys)}..{max(ys)} (h {max(ys) - min(ys) + 1})")
    return 0


def cmd_census(args) -> int:
    im = load(args.png)
    counts = Counter(im.getdata())
    total = im.size[0] * im.size[1]
    for c, n in counts.most_common(args.top):
        print(f"  #{hexs(c)}  {n:8d}  {100.0 * n / total:5.2f}%")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("runs", "edges"):
        p = sub.add_parser(name)
        p.add_argument("png")
        p.add_argument("--row", type=int)
        p.add_argument("--col", type=int)
        p.add_argument("--min", type=int, default=1,
                       help="ignore runs shorter than this (drops antialiasing)")

    p = sub.add_parser("at")
    p.add_argument("png")
    p.add_argument("x", type=int)
    p.add_argument("y", type=int)

    p = sub.add_parser("find")
    p.add_argument("png")
    p.add_argument("color")

    p = sub.add_parser("census")
    p.add_argument("png")
    p.add_argument("--top", type=int, default=14)

    args = ap.parse_args()
    if args.cmd in ("runs", "edges") and (args.row is None) == (args.col is None):
        ap.error("give exactly one of --row / --col")
    return {"runs": cmd_runs, "edges": cmd_edges, "at": cmd_at,
            "find": cmd_find, "census": cmd_census}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
