"""Generic layout arithmetic.

No app metrics -- callers pass their own floors and gutters in.
"""

from __future__ import annotations


def allocate(weights: list[float], total_w: float, min_w: float) -> list[float]:
    """Split `total_w` by weight, but never below `min_w`.

    A disk map enforces a floor so a 260 MB EFI partition stays legible next to
    a 465 GB one. Undersized segments take their floor, and the rest give up the
    difference in proportion to their own share.

    Note what this deliberately does NOT do: it never inflates a small segment
    above `min_w`. A real capture confirms tiny partitions collapse to about the
    bare floor and let their labels clip mid-glyph, so the map stays honestly
    proportional rather than lying to make small things readable.
    """
    n = len(weights)
    if n == 0:
        return []
    if total_w <= min_w * n:
        return [total_w / n] * n
    total = sum(weights) or 1.0
    out = [total_w * wt / total for wt in weights]
    while True:
        short = [i for i, v in enumerate(out) if v < min_w]
        flex = [i for i, v in enumerate(out) if v > min_w]
        if not short or not flex:
            break
        deficit = sum(min_w - out[i] for i in short)
        pool = sum(out[i] for i in flex)
        for i in short:
            out[i] = min_w
        for i in flex:
            out[i] -= deficit * out[i] / pool
        if all(v >= min_w - 1e-9 for v in out):
            break
    return out


def wrap_text(c, text: str, kind: str, size: float, max_w: float) -> list[str]:
    """Greedy word wrap against the canvas's own text metrics.

    A word longer than `max_w` is left to overflow rather than broken -- egui
    does the same for an unbreakable run, and a path or filename split
    mid-token would be worse than one that runs long.
    """
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if cur and c.measure(trial, kind, size) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines
