"""Diff and copy `core/` between wiki checkouts.

Each wiki carries its own copy of core/ so a checkout stays self-contained -- no
shared parent directory, no submodule, nothing to go missing when someone clones
one wiki on its own. The cost of that is drift, and this script is what keeps it
visible.

    python core/sync_core.py --to   ~/other.wiki/tools/mockgen   # push
    python core/sync_core.py --from ~/other.wiki/tools/mockgen   # pull
    python core/sync_core.py --diff ~/other.wiki/tools/mockgen   # just look

Copying bumps nothing automatically: VERSION is edited by hand when core changes,
so a mismatch means someone changed core without saying so. After pulling, the
receiving wiki MUST re-render and byte-compare -- a core change that alters even
one pixel is a bug in the change, not an improvement to the wiki.
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _files(root: Path) -> dict[str, Path]:
    return {
        p.relative_to(root).as_posix(): p
        for p in sorted(root.rglob("*.py"))
        if "__pycache__" not in p.parts
    } | {"VERSION": root / "VERSION"}


def _version(root: Path) -> str:
    p = root / "VERSION"
    return p.read_text().strip() if p.exists() else "(none)"


def compare(a: Path, b: Path) -> list[str]:
    """Report differences between two core/ trees. Returns the differing keys."""
    fa, fb = _files(a), _files(b)
    print(f"A {a}  VERSION {_version(a)}")
    print(f"B {b}  VERSION {_version(b)}")
    diffs = []
    for k in sorted(set(fa) | set(fb)):
        pa, pb = fa.get(k), fb.get(k)
        if pa is None or not pa.exists():
            print(f"  only in B: {k}")
            diffs.append(k)
        elif pb is None or not pb.exists():
            print(f"  only in A: {k}")
            diffs.append(k)
        elif not filecmp.cmp(pa, pb, shallow=False):
            print(f"  differs  : {k}")
            diffs.append(k)
    if not diffs:
        print("  identical")
    return diffs


def copy(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    for k, p in _files(src).items():
        if not p.exists():
            continue
        target = dst / k
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, target)
        print(f"  copied {k}")
    print(f"core {_version(src)} -> {dst}")
    print("Now re-render that wiki and byte-compare. Any pixel that moved is a "
          "bug in the core change.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--to", metavar="MOCKGEN_DIR", help="push this core to there")
    g.add_argument("--from", dest="frm", metavar="MOCKGEN_DIR",
                   help="pull that core into here")
    g.add_argument("--diff", metavar="MOCKGEN_DIR", help="compare only")
    args = ap.parse_args(argv)

    other_mockgen = Path(args.to or args.frm or args.diff).expanduser().resolve()
    other = other_mockgen / "core"
    if args.diff:
        compare(HERE, other)
        return 0
    if args.to:
        if not other_mockgen.is_dir():
            print(f"not a directory: {other_mockgen}", file=sys.stderr)
            return 1
        copy(HERE, other)
        return 0
    if not other.is_dir():
        print(f"no core/ in {other_mockgen}", file=sys.stderr)
        return 1
    copy(other, HERE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
