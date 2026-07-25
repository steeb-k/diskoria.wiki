"""Self-tests for the parts of core/ a wiki's byte-comparison cannot cover.

    python core/test_core.py

The retrofit gate (render everything, byte-compare against the previous output)
proves that canvas/egui/tables/modals still draw exactly what they drew before.
It says nothing about code no wiki uses yet -- charts.py in particular. These
tests stand in for that until a real capture confirms the chart drawing.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import colors, egui, layout  # noqa: E402
from core.charts import HeatRamp, _nice_step  # noqa: E402


class HeatRampTest(unittest.TestCase):
    """The ramp is transcribed from Diskoria's `sector_cell_color` in app.rs.

    That function is the source of truth; these assertions re-implement its
    arithmetic independently and check the two agree.
    """

    def setUp(self):
        self.r = HeatRamp.diskoria()

    def rust(self, t, lo, hi):
        """`sector_cell_color`, transcribed straight from the Rust."""
        if t is None:
            return (244, 67, 54, 255)
        if t >= 200.0:
            return (255, 193, 7, 255)
        if lo >= hi:
            return (76, 175, 80, 255)
        rng = max(hi - lo, 0.1)
        f = min(1.0, max(0.0, (t - lo) / rng))
        return (int(76.0 - 61.0 * f), int(175.0 - 125.0 * f),
                int(80.0 - 62.0 * f), 255)

    def test_matches_the_app_across_the_range(self):
        lo, hi = 6.0, 190.0
        for i in range(0, 2001):
            t = i / 10.0
            self.assertEqual(self.r.color(t, lo, hi), self.rust(t, lo, hi),
                             f"ramp diverges at {t} ms")

    def test_fixed_states(self):
        self.assertEqual(self.r.color(None, 1.0, 9.0), self.r.bad)
        self.assertEqual(self.r.color(200.0, 1.0, 9.0), self.r.slow)
        self.assertEqual(self.r.color(1e6, 1.0, 9.0), self.r.slow)

    def test_uncalibrated_run_reads_as_good(self):
        # Before a run establishes a spread, everything is `good` rather than a
        # meaningless gradient. lo == hi and lo > hi both count.
        self.assertEqual(self.r.color(5.0, 0.0, 0.0), self.r.good)
        self.assertEqual(self.r.color(5.0, 9.0, 1.0), self.r.good)

    def test_endpoints(self):
        self.assertEqual(self.r.color(6.0, 6.0, 190.0), self.r.good)
        # The slow end of the ramp, reached just under the slow threshold.
        self.assertEqual(self.r.color(190.0, 6.0, 190.0), self.r.hot)

    def test_truncates_like_the_rust_cast(self):
        # `as u8` truncates. Rounding instead would shift about half the ramp
        # by one level -- invisible per pixel, wrong across a 1000-cell grid.
        lo, hi = 0.0, 100.0
        f = 0.5
        self.assertEqual(self.r.color(f * 100.0, lo, hi)[0], int(76.0 - 61.0 * f))


class NiceStepTest(unittest.TestCase):
    def test_returns_round_intervals(self):
        for span in (1, 7, 12, 95, 350, 931.5, 4200):
            step = _nice_step(span, 8)
            self.assertGreater(step, 0)
            mantissa = step / (10.0 ** int(__import__("math").floor(
                __import__("math").log10(step))))
            self.assertIn(round(mantissa, 6), (1.0, 2.0, 5.0, 10.0))

    def test_degenerate_span(self):
        self.assertEqual(_nice_step(0, 8), 1.0)
        self.assertEqual(_nice_step(-5, 8), 1.0)


class ColorTest(unittest.TestCase):
    def test_tint_truncates(self):
        # int(), matching Rust's `as u8`.
        self.assertEqual(colors.tint((0, 0, 0, 255), 0.5, (255, 255, 255, 255)),
                         (127, 127, 127, 255))

    def test_tint_carries_alpha_through(self):
        self.assertEqual(colors.tint((0, 0, 0, 40), 1.0, (255, 255, 255, 255))[3], 40)

    def test_hexc(self):
        self.assertEqual(colors.hexc("#0078D4"), (0, 120, 212, 255))
        self.assertEqual(colors.hexc("0078D4", 128), (0, 120, 212, 128))

    def test_text_on_picks_the_readable_one(self):
        self.assertEqual(colors.text_on((255, 255, 255, 255)), colors.BLACK)
        self.assertEqual(colors.text_on((0, 0, 0, 255)), colors.WHITE)
        # The case this exists for: a pale accent must not take white text.
        self.assertEqual(colors.text_on(colors.hexc("F2F2F2")), colors.BLACK)

    def test_text_on_min_is_diskorias_rule_not_max_contrast(self):
        # An accent where white is legible (>= 3.0) but black would score
        # higher. Diskoria keeps white; a max-contrast rule would not.
        accent = colors.hexc("8E44AD")   # Waltz, the app's default
        self.assertGreaterEqual(colors.contrast_ratio(colors.WHITE, accent), 3.0)
        self.assertEqual(colors.text_on_min(accent), colors.WHITE)
        # Pale accents still flip to black -- the bug this exists for.
        self.assertEqual(colors.text_on_min(colors.WHITE), colors.BLACK)
        self.assertEqual(colors.text_on_min(colors.hexc("F0F0F0")), colors.BLACK)
        # Cha-Cha (yellow) and Quickstep (grey) from the palette.
        self.assertEqual(colors.text_on_min(colors.hexc("F1C40F")), colors.BLACK)
        self.assertEqual(colors.text_on_min(colors.hexc("A0A0A0")), colors.BLACK)
        # Dark accents keep white.
        self.assertEqual(colors.text_on_min(colors.hexc("3498DB")), colors.WHITE)
        self.assertEqual(colors.text_on_min(colors.BLACK), colors.WHITE)

    def test_blend_linear_matches_measured_captures(self):
        # MEASURED off Diskoria captures: the selected sidebar nav row, with
        # three different pinned accents, over sb_bg #252525. See README.txt.
        sb = colors.hexc("252525")
        alpha = 0.128
        for accent, measured in (("8E44AD", "412B4B"),
                                 ("3498DB", "28445B"),
                                 ("F1C40F", "635323")):
            got = colors.blend_linear(sb, colors.hexc(accent), alpha)
            want = colors.hexc(measured)
            for k in range(3):
                self.assertLessEqual(
                    abs(got[k] - want[k]), 1,
                    f"accent {accent}: got {got} want {want}")

    def test_srgb_blend_cannot_fit_those_captures(self):
        # The trap: an sRGB blend reproduces the purple case exactly and is
        # still wrong. This test exists so nobody "simplifies" blend_linear
        # back to blend.
        sb = colors.hexc("252525")
        yellow = colors.hexc("F1C40F")
        want = colors.hexc("635323")
        best = min(
            (max(abs(colors.blend(sb, yellow, a / 1000.0)[k] - want[k])
                 for k in range(3))
             for a in range(1, 1000)),
        )
        self.assertGreater(best, 1, "sRGB blend should NOT be able to fit this")

    def test_contrast_ratio_bounds(self):
        self.assertAlmostEqual(
            colors.contrast_ratio(colors.WHITE, colors.BLACK), 21.0, places=2)
        self.assertAlmostEqual(
            colors.contrast_ratio(colors.WHITE, colors.WHITE), 1.0, places=6)


class AllocateTest(unittest.TestCase):
    def test_respects_the_floor_without_inflating(self):
        out = layout.allocate([1000.0, 1.0], 400.0, 24.0)
        self.assertAlmostEqual(sum(out), 400.0, places=6)
        self.assertAlmostEqual(min(out), 24.0, places=6)

    def test_gives_up_when_there_is_no_room(self):
        out = layout.allocate([1.0, 1.0, 1.0], 30.0, 24.0)
        self.assertEqual(out, [10.0, 10.0, 10.0])

    def test_empty(self):
        self.assertEqual(layout.allocate([], 100.0, 10.0), [])


class EguiDefaultsTest(unittest.TestCase):
    def test_known_versions_agree(self):
        # VERIFIED against the crate sources: no Color32 constant or spacing
        # value changed between 0.29.1 and 0.31.1. If this ever fails, egui
        # changed a default and both tables need re-checking.
        self.assertEqual(egui.VERSIONS["0.29"], egui.VERSIONS["0.31"])

    def test_button_defaults(self):
        class P:
            name = "dark"
        self.assertEqual(egui.button_fill(P(), "0.29"), (60, 60, 60, 255))
        self.assertEqual(egui.button_text(P(), "0.31"), (180, 180, 180, 255))

    def test_unknown_version_names_itself(self):
        with self.assertRaises(KeyError) as cm:
            egui.defaults("0.99", "dark")
        self.assertIn("0.99", str(cm.exception))


if __name__ == "__main__":
    unittest.main(verbosity=2)
