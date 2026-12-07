# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the measure/act loop (controller.py)."""

import cmath
import math
import unittest

from human_quantum_controller import controller as ct
from human_quantum_controller import honeycomb as hc
from human_quantum_controller import microtubule as mt
from human_quantum_controller import square as sq


class TestLoopBasics(unittest.TestCase):
    def test_loop_returns_valid_numbers(self):
        r = ct.run_loop([mt.axial_path(6), mt.helical_path(6)], 42,
                        0.1, 0.3, False, lattice=hc)
        self.assertEqual(len(r["vs"]), 400)
        self.assertTrue(0.0 <= r["mean_v"] <= 1.0)
        self.assertTrue(0.0 <= r["dwell"] <= 1.0)
        self.assertEqual(r["actions"], 0)  # controller OFF takes no actions
        self.assertGreater(r["mean_intensity"], 0.0)

    def test_loop_is_reproducible(self):
        pair = [mt.axial_path(6), mt.helical_path(6)]
        a = ct.run_loop(pair, 7, 0.1, 0.4, True, lattice=hc)
        b = ct.run_loop(pair, 7, 0.1, 0.4, True, lattice=hc)
        self.assertEqual(a["vs"], b["vs"])
        self.assertEqual(a["actions"], b["actions"])

    def test_no_disturbance_is_constant(self):
        # sigma = 0, epsilon = 0: every step has the same V (the
        # disordered pair's V, which sits near the no-disorder
        # design value but is not identical to it).
        r = ct.run_loop([mt.axial_path(6), mt.helical_path(6)], 42,
                        0.0, 0.0, False, lattice=hc)
        self.assertTrue(all(v == r["vs"][0] for v in r["vs"]))
        self.assertAlmostEqual(r["mean_v"], r["design_v"], places=2)

    def test_controller_acts_only_below_threshold(self):
        # At baseline the honeycomb pair never drops below 0.85.
        r = ct.run_loop([mt.axial_path(6), mt.helical_path(6)], 42,
                        0.0, 0.0, True, lattice=hc)
        self.assertEqual(r["actions"], 0)
        # Under noise it acts on some steps, never on all of them.
        r2 = ct.run_loop([mt.axial_path(6), mt.helical_path(6)], 42,
                         0.3, 0.6, True, lattice=hc)
        self.assertGreater(r2["actions"], 0)
        self.assertLess(r2["actions"], 400)

    def test_square_pair_design_v(self):
        pair = [sq.straight_path((1, 0), 6), sq.path_with_turns(6, 1)]
        self.assertAlmostEqual(ct.design_visibility(pair, lattice=sq),
                               0.7082, places=3)


class TestDeterministicMirrorCase(unittest.TestCase):
    def test_hand_recomputed_case(self):
        # Independent hand computation, no package helpers:
        # a1 = 0.125 (0 turns), a2 = 0.125 * 0.8**2.5 (5 turns),
        # design phase -pi/3, disturbance -0.5 rad.
        a1 = 0.125
        a2 = 0.125 * (0.8 ** 2.5)
        design = -math.pi / 3.0
        raw = design - 0.5
        corrected = design + (1.0 - 0.8) * (-0.5)

        def vis(dphi):
            return abs(a1 + a2 * cmath.exp(1j * dphi)) / (a1 + a2)

        case = ct.deterministic_mirror_case()
        self.assertAlmostEqual(case["design_v"], vis(design), places=9)
        self.assertAlmostEqual(case["v_raw"], vis(raw), places=9)
        self.assertAlmostEqual(case["v_corrected"], vis(corrected), places=9)
        self.assertAlmostEqual(case["v_mirror"], case["v_raw"], places=12)
        self.assertAlmostEqual(case["v_raw"], 0.7402, places=3)
        self.assertAlmostEqual(case["v_corrected"], 0.8528, places=3)
        self.assertGreater(case["v_corrected"] - case["v_raw"], 0.05)
        self.assertAlmostEqual(case["d"] + case["c"], 1.0, places=12)


class TestNull(unittest.TestCase):
    def test_null_stays_dark_with_controller_on(self):
        # Scrambled phases, controller ON, pilot seed: mean V < 0.15.
        r = ct.run_null(99)
        self.assertLess(r["mean_v"], 0.15)
        self.assertEqual(len(r["vs"]), 400)


if __name__ == "__main__":
    unittest.main()
