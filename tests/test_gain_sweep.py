# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the gain sweep and the no-lag variant (v0.1.1).

New-quantity directions are checked on the pilot seed 99; the
frozen seeds are used only for the v0.1.0 reproduction check and
for the sweep-wiring check (helper at kappa = 0.8 must equal the
v0.1.0 point estimate).
"""

import cmath
import math
import unittest

from human_quantum_controller import controller as ct
from human_quantum_controller import honeycomb as hc
from human_quantum_controller import human as hu
from human_quantum_controller import lab
from human_quantum_controller import microtubule as mt
from human_quantum_controller import square as sq

PILOT = 99
SIGMA = 0.1
EPS = 0.6


def _hc_pair():
    return [mt.axial_path(6), mt.helical_path(6)]


def _sq_pair():
    return [sq.straight_path((1, 0), 6), sq.path_with_turns(6, 1)]


class TestKappaWiring(unittest.TestCase):
    def test_kappa_zero_is_noop(self):
        # kappa = 0: the correction is identically zero, so ON must
        # equal OFF exactly, visibility list for visibility list.
        for lattice, pair in ((hc, _hc_pair()), (sq, _sq_pair())):
            off = ct.run_loop(pair, PILOT, SIGMA, EPS, False,
                              lattice=lattice)
            on_lag = ct.run_loop(pair, PILOT, SIGMA, EPS, True,
                                 lattice=lattice, kappa=0.0)
            on_nl = ct.run_loop(pair, PILOT, SIGMA, EPS, True,
                                lattice=lattice, kappa=0.0, lag=False)
            self.assertEqual(on_lag["vs"], off["vs"])
            self.assertEqual(on_nl["vs"], off["vs"])
            self.assertEqual(on_lag["mean_v"], off["mean_v"])

    def test_default_kappa_reproduces_v010(self):
        # The default gain is the v0.1.0 gain: the sweep helper at
        # kappa = 0.8, lagged, must equal the claim (3) point
        # estimate exactly.
        claim3 = lab.claim_control()
        sweep = lab._sweep(lab.FROZEN_SEEDS, hc, _hc_pair(), SIGMA, True,
                           kappa=0.8, lag=True)
        self.assertEqual(sweep["mean_v"], claim3["hc_on_mean_v"])
        sweep_sq = lab._sweep(lab.FROZEN_SEEDS, sq, _sq_pair(), SIGMA,
                              True, kappa=0.8, lag=True)
        self.assertEqual(sweep_sq["mean_v"], claim3["sq_on_mean_v"])

    def test_correction_gain_values(self):
        self.assertAlmostEqual(hu.correction(0.5, kappa=0.5), 0.25,
                               places=12)
        self.assertAlmostEqual(hu.correction(0.5, kappa=1.0), 0.5,
                               places=12)
        self.assertAlmostEqual(hu.correction(0.5, kappa=0.0), 0.0,
                               places=12)
        self.assertAlmostEqual(hu.correction(-0.5, kappa=0.8), -0.4,
                               places=12)


class TestNoLagBasics(unittest.TestCase):
    def test_control_off_identical(self):
        # With control off, the two variants face identical
        # disturbances and apply no correction: identical lists.
        for lattice, pair in ((hc, _hc_pair()), (sq, _sq_pair())):
            lag = ct.run_loop(pair, PILOT, SIGMA, EPS, False,
                              lattice=lattice)
            nolag = ct.run_loop_nolag(pair, PILOT, SIGMA, EPS, False,
                                      lattice=lattice)
            self.assertEqual(nolag["vs"], lag["vs"])
            self.assertEqual(nolag["mean_v"], lag["mean_v"])

    def test_dispatch_matches_direct_call(self):
        # run_loop(..., lag=False) dispatches to run_loop_nolag.
        a = ct.run_loop(_hc_pair(), PILOT, SIGMA, EPS, True, lattice=hc,
                        kappa=0.8, lag=False)
        b = ct.run_loop_nolag(_hc_pair(), PILOT, SIGMA, EPS, True,
                              lattice=hc, kappa=0.8)
        self.assertEqual(a["vs"], b["vs"])
        self.assertEqual(a["actions"], b["actions"])

    def test_nolag_is_reproducible(self):
        a = ct.run_loop_nolag(_hc_pair(), PILOT, SIGMA, 0.4, True,
                              lattice=hc, kappa=1.0)
        b = ct.run_loop_nolag(_hc_pair(), PILOT, SIGMA, 0.4, True,
                              lattice=hc, kappa=1.0)
        self.assertEqual(a["vs"], b["vs"])
        self.assertEqual(a["actions"], b["actions"])

    def test_nolag_baseline_no_disturbance(self):
        # sigma = 0, epsilon = 0: honeycomb never acts (V stays at
        # the seed's disordered pair value, 0.8807 on seed 99, which
        # is above the threshold); square acts every step but the
        # error is zero, so the correction is zero and V stays at
        # the seed's disordered pair value (0.7113 on seed 99).
        # In both cases no-lag ON must equal the OFF run exactly.
        r = ct.run_loop_nolag(_hc_pair(), PILOT, 0.0, 0.0, True,
                              lattice=hc)
        off = ct.run_loop(_hc_pair(), PILOT, 0.0, 0.0, False,
                          lattice=hc)
        self.assertEqual(r["actions"], 0)
        self.assertEqual(r["vs"], off["vs"])
        self.assertAlmostEqual(r["mean_v"], 0.8807, places=3)
        r2 = ct.run_loop_nolag(_sq_pair(), PILOT, 0.0, 0.0, True,
                               lattice=sq)
        off2 = ct.run_loop(_sq_pair(), PILOT, 0.0, 0.0, False,
                           lattice=sq)
        self.assertEqual(r2["actions"], 400)
        self.assertEqual(r2["vs"], off2["vs"])
        self.assertAlmostEqual(r2["mean_v"], 0.7113, places=3)

    def test_nolag_acts_only_below_threshold(self):
        # Under noise it acts on some steps, never on all of them
        # (honeycomb); the square acts on most steps by design.
        r = ct.run_loop_nolag(_hc_pair(), PILOT, 0.3, 0.6, True,
                              lattice=hc)
        self.assertGreater(r["actions"], 0)
        self.assertLess(r["actions"], 400)


class TestDeterministicCorrection(unittest.TestCase):
    def test_hand_recomputed_case(self):
        # Independent hand computation, no package helpers:
        # a1 = 0.125 (0 turns), a2 = 0.125 * 0.8**2.5 (5 turns),
        # design phase -pi/3, disturbance -0.5 rad.
        a1 = 0.125
        a2 = 0.125 * (0.8 ** 2.5)
        design = -math.pi / 3.0

        def vis(dphi):
            return abs(a1 + a2 * cmath.exp(1j * dphi)) / (a1 + a2)

        for kappa, expected in ((0.0, 0.7402), (0.5, 0.8137),
                                (0.8, 0.8528), (1.0, 0.8766)):
            case = ct.deterministic_correction_case(-0.5, kappa=kappa)
            self.assertAlmostEqual(case["design_v"], vis(design),
                                   places=9)
            self.assertAlmostEqual(case["v_raw"], vis(design - 0.5),
                                   places=9)
            self.assertAlmostEqual(
                case["v_corrected"],
                vis(design + (1.0 - kappa) * (-0.5)), places=9)
            self.assertAlmostEqual(case["v_corrected"], expected,
                                   places=3)

    def test_kappa_one_restores_design_exactly(self):
        case = ct.deterministic_correction_case(-0.5, kappa=1.0)
        self.assertAlmostEqual(case["v_corrected"], case["design_v"],
                               places=12)

    def test_kappa_08_matches_v010_mirror_case(self):
        case = ct.deterministic_correction_case(-0.5, kappa=0.8)
        mirror_case = ct.deterministic_mirror_case(-0.5)
        self.assertAlmostEqual(case["v_corrected"],
                               mirror_case["v_corrected"], places=12)


class TestGainDirectionsPilot(unittest.TestCase):
    def test_gap_grows_with_kappa_pilot(self):
        # Pilot seed 99: the lagged gap at epsilon = 0.6 grows with
        # kappa on both lattices.
        for lattice, pair in ((hc, _hc_pair()), (sq, _sq_pair())):
            gaps = []
            for kappa in (0.5, 0.8, 1.0):
                off = ct.run_loop(pair, PILOT, SIGMA, EPS, False,
                                  lattice=lattice)
                on = ct.run_loop(pair, PILOT, SIGMA, EPS, True,
                                 lattice=lattice, kappa=kappa)
                gaps.append(on["mean_v"] - off["mean_v"])
            self.assertLess(gaps[0], gaps[1])
            self.assertLess(gaps[1], gaps[2])

    def test_nolag_beats_lagged_pilot(self):
        # Pilot seed 99: the no-lag gap at epsilon = 0.6 beats the
        # lagged gap on both lattices, at kappa = 0.8 and 1.0.
        for lattice, pair in ((hc, _hc_pair()), (sq, _sq_pair())):
            off = ct.run_loop(pair, PILOT, SIGMA, EPS, False,
                              lattice=lattice)
            for kappa in (0.8, 1.0):
                lag = ct.run_loop(pair, PILOT, SIGMA, EPS, True,
                                  lattice=lattice, kappa=kappa)
                nolag = ct.run_loop_nolag(pair, PILOT, SIGMA, EPS, True,
                                          lattice=lattice, kappa=kappa)
                self.assertGreater(nolag["mean_v"] - off["mean_v"],
                                   lag["mean_v"] - off["mean_v"])

    def test_nolag_exceeds_design_pilot(self):
        # Pilot seed 99, the direction that falsifies the strict
        # lag-plus-gating hypothesis: the no-lag ON mean V sits
        # ABOVE the design value on both lattices (kappa = 0.8).
        hc_on = ct.run_loop_nolag(_hc_pair(), PILOT, SIGMA, EPS, True,
                                  lattice=hc, kappa=0.8)
        self.assertGreater(hc_on["mean_v"], 0.8766)
        sq_on = ct.run_loop_nolag(_sq_pair(), PILOT, SIGMA, EPS, True,
                                  lattice=sq, kappa=0.8)
        self.assertGreater(sq_on["mean_v"], 0.7082)


if __name__ == "__main__":
    unittest.main()
