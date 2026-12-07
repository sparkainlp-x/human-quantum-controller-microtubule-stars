# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the controller rule, the mirror, and Earth labelling."""

import math
import unittest

from human_quantum_controller import human as hu


class TestControllerRule(unittest.TestCase):
    def test_decide_threshold(self):
        self.assertTrue(hu.decide(0.84))
        self.assertTrue(hu.decide(0.0))
        self.assertFalse(hu.decide(0.85))
        self.assertFalse(hu.decide(1.0))

    def test_correction_gain(self):
        self.assertAlmostEqual(hu.correction(0.5), 0.4, places=12)
        self.assertAlmostEqual(hu.correction(-0.5), -0.4, places=12)
        self.assertAlmostEqual(hu.correction(0.0), 0.0, places=12)

    def test_correction_never_removes_all(self):
        # kappa = 0.8 < 1: one correction never removes the whole error.
        self.assertLess(abs(hu.correction(1.0)), 1.0)

    def test_wrap_phase(self):
        self.assertAlmostEqual(hu.wrap_phase(3 * math.pi), -math.pi, places=12)
        # -3*pi is pi mod 2*pi; the range (-pi, pi] maps it to -pi.
        self.assertAlmostEqual(hu.wrap_phase(-3 * math.pi), -math.pi, places=12)
        self.assertAlmostEqual(hu.wrap_phase(0.5), 0.5, places=12)

    def test_step_label(self):
        self.assertEqual(hu.STEP_LABEL, "one measurement")
        self.assertEqual(hu.earth_label(3), "measurement #3 on Earth")


class TestSlideAndMirror(unittest.TestCase):
    def test_d_plus_c_is_one(self):
        for t in (0.0, 0.3, math.pi / 4, 1.1, math.pi / 2):
            self.assertAlmostEqual(hu.d_of(t) + hu.c_of(t), 1.0, places=12)

    def test_d_c_endpoints(self):
        self.assertAlmostEqual(hu.d_of(0.0), 1.0, places=12)
        self.assertAlmostEqual(hu.c_of(0.0), 0.0, places=12)
        self.assertAlmostEqual(hu.d_of(math.pi / 2), 0.0, places=12)
        self.assertAlmostEqual(hu.c_of(math.pi / 2), 1.0, places=12)

    def test_mirror_swaps_d_c(self):
        for t in (0.0, 0.2, math.pi / 4, 1.0, math.pi / 2):
            self.assertAlmostEqual(hu.d_of(hu.mirror(t)), hu.c_of(t), places=12)
            self.assertAlmostEqual(hu.c_of(hu.mirror(t)), hu.d_of(t), places=12)

    def test_mirror_is_involution(self):
        for t in (0.0, 0.2, math.pi / 4, 1.0, math.pi / 2):
            self.assertAlmostEqual(hu.self_cycle(t), t, places=12)

    def test_opposite_also_swaps(self):
        for t in (0.0, 0.2, math.pi / 4):
            self.assertAlmostEqual(hu.d_of(hu.opposite(t)), hu.c_of(t), places=12)

    def test_cross_with_opposite_is_zero(self):
        for t in (0.0, 0.2, math.pi / 4, 1.0):
            m = hu.mirror_vs_opposite(t)
            self.assertAlmostEqual(m["cross_with_opposite"], 0.0, places=12)

    def test_cross_with_mirror_is_sin_2theta(self):
        for t in (0.0, 0.2, math.pi / 4, 1.0):
            m = hu.mirror_vs_opposite(t)
            self.assertAlmostEqual(m["cross_with_mirror"], math.sin(2 * t), places=12)

    def test_slide_from_amplitudes(self):
        s = hu.slide_from_amplitudes(0.125 + 0j, 0.07155 + 0j)
        self.assertAlmostEqual(s["d"] + s["c"], 1.0, places=12)
        self.assertGreater(s["d"], s["c"])  # first path carries more
        # Mirror of that slide swaps the shares.
        m = hu.mirror_observe(s["theta"])
        self.assertAlmostEqual(m["d_through_mirror"], s["c"], places=12)
        self.assertAlmostEqual(m["c_through_mirror"], s["d"], places=12)


if __name__ == "__main__":
    unittest.main()
