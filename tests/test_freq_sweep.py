# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the drive-frequency sweep and the phase-noise sweep (v0.1.2).

New-quantity directions are checked on the pilot seed 99; the
frozen seeds are used only for the sweep-wiring check (the period
sweep at period 500 must equal the v0.1.0 point estimate).
"""

import unittest

from human_quantum_controller import controller as ct
from human_quantum_controller import honeycomb as hc
from human_quantum_controller import lab
from human_quantum_controller import microtubule as mt
from human_quantum_controller import square as sq
from human_quantum_controller import stars as st

PILOT = 99
SIGMA = 0.1
EPS = 0.6
KAPPA = 0.8
PERIODS = (500, 100, 25, 12)


def _hc_pair():
    return [mt.axial_path(6), mt.helical_path(6)]


def _sq_pair():
    return [sq.straight_path((1, 0), 6), sq.path_with_turns(6, 1)]


def _gap(lattice, pair, sigma, epsilon, kappa, lag, period):
    modes = st.modes_for_period(period)
    off = ct.run_loop(pair, PILOT, sigma, epsilon, False,
                      lattice=lattice, modes=modes)
    on = ct.run_loop(pair, PILOT, sigma, epsilon, True, lattice=lattice,
                     kappa=kappa, lag=lag, modes=modes)
    return on["mean_v"] - off["mean_v"]


class TestModesForPeriod(unittest.TestCase):
    def test_period_500_is_the_default_mode(self):
        self.assertEqual(st.modes_for_period(500), st.DEFAULT_MODES)
        self.assertAlmostEqual(st.drive_period_steps(
            st.modes_for_period(12)), 12.0, places=9)

    def test_same_amplitude_at_every_period(self):
        # The sweep changes only the frequency: the drive peaks at
        # epsilon at every period (quarter-period value is 1.0;
        # the quarter period need not be an integer step).
        for p in PERIODS:
            modes = st.modes_for_period(p)
            self.assertAlmostEqual(st.drive_value(p / 4.0, modes), 1.0,
                                   places=9)
            self.assertAlmostEqual(st.drive_phase(p / 4.0, EPS, modes),
                                   EPS, places=9)

    def test_max_step_change_values(self):
        # Exact maxima at epsilon = 0.6: 0.0075 / 0.0377 / 0.1504 /
        # 0.3106 rad per step — the sweep spans the noise scale
        # (relative-phase noise std 0.1414 at sigma = 0.1).
        expected = {500: 0.0075, 100: 0.0377, 25: 0.1504, 12: 0.3106}
        for p, value in expected.items():
            self.assertAlmostEqual(
                st.max_step_change(EPS, st.modes_for_period(p)),
                value, places=3)

    def test_bad_period_rejected(self):
        with self.assertRaises(ValueError):
            st.modes_for_period(0)
        with self.assertRaises(ValueError):
            st.modes_for_period(-12)


class TestModesThreading(unittest.TestCase):
    def test_modes_none_equals_default_and_period_500(self):
        # modes=None, the default modes, and modes_for_period(500)
        # are the same drive: identical visibility lists, both
        # variants, both lattices.
        for lattice, pair in ((hc, _hc_pair()), (sq, _sq_pair())):
            for lag in (True, False):
                a = ct.run_loop(pair, PILOT, SIGMA, EPS, True,
                                lattice=lattice, kappa=KAPPA, lag=lag)
                b = ct.run_loop(pair, PILOT, SIGMA, EPS, True,
                                lattice=lattice, kappa=KAPPA, lag=lag,
                                modes=st.DEFAULT_MODES)
                c = ct.run_loop(pair, PILOT, SIGMA, EPS, True,
                                lattice=lattice, kappa=KAPPA, lag=lag,
                                modes=st.modes_for_period(500))
                self.assertEqual(a["vs"], b["vs"])
                self.assertEqual(a["vs"], c["vs"])


class TestFrequencyDirectionsPilot(unittest.TestCase):
    def test_lagged_gap_survives_fast_drive_pilot(self):
        # Pilot seed 99: the lagged gap at period 12 is NOT near
        # zero on either lattice (0.0260 honeycomb, 0.0223 square)
        # — the direction that falsifies the collapse prediction.
        for lattice, pair in ((hc, _hc_pair()), (sq, _sq_pair())):
            self.assertGreater(_gap(lattice, pair, SIGMA, EPS, KAPPA,
                                    True, 12), 0.01)

    def test_nolag_gap_positive_at_every_period_pilot(self):
        for lattice, pair, bar in ((hc, _hc_pair(), 0.01),
                                   (sq, _sq_pair(), 0.02)):
            for p in PERIODS:
                self.assertGreater(_gap(lattice, pair, SIGMA, EPS,
                                        KAPPA, False, p), bar)

    def test_nolag_advantage_flat_across_periods_pilot(self):
        # Pilot seed 99: the no-lag advantage grows by less than
        # 0.005 from period 500 to period 12 on both lattices
        # (honeycomb +0.0026, square +0.0024).
        for lattice, pair in ((hc, _hc_pair()), (sq, _sq_pair())):
            adv_500 = _gap(lattice, pair, SIGMA, EPS, KAPPA, False, 500) \
                - _gap(lattice, pair, SIGMA, EPS, KAPPA, True, 500)
            adv_12 = _gap(lattice, pair, SIGMA, EPS, KAPPA, False, 12) \
                - _gap(lattice, pair, SIGMA, EPS, KAPPA, True, 12)
            self.assertLess(adv_12 - adv_500, 0.005)


class TestSigmaDirectionsPilot(unittest.TestCase):
    def test_square_advantage_shrinks_with_sigma_pilot(self):
        # Pilot seed 99, period 500: the square no-lag advantage
        # FALLS with sigma (0.0261 -> 0.0164) — the direction that
        # falsifies the growth prediction.
        advs = []
        for s in (0.05, 0.1, 0.2, 0.3):
            modes = st.modes_for_period(500)
            off = ct.run_loop(_sq_pair(), PILOT, s, EPS, False,
                              lattice=sq, modes=modes)
            lag = ct.run_loop(_sq_pair(), PILOT, s, EPS, True,
                              lattice=sq, kappa=KAPPA, modes=modes)
            nolag = ct.run_loop(_sq_pair(), PILOT, s, EPS, True,
                                lattice=sq, kappa=KAPPA, lag=False,
                                modes=modes)
            advs.append((nolag["mean_v"] - off["mean_v"])
                        - (lag["mean_v"] - off["mean_v"]))
        self.assertLess(advs[3], advs[0])
        self.assertLess(advs[2], advs[0])


class TestFrequencyWiring(unittest.TestCase):
    def test_period_500_sweep_equals_claim_3(self):
        # The period sweep at period 500, kappa = 0.8, lagged, must
        # equal the v0.1.0 point estimate (claim (3) gap at
        # epsilon = 0.6) exactly, on both lattices.
        claim3 = lab.claim_control()
        for lattice, pair in ((hc, _hc_pair()), (sq, _sq_pair())):
            sweep = lab._period_sweep(lab.FROZEN_SEEDS, lattice, pair,
                                      SIGMA, EPS, KAPPA, True)
            self.assertAlmostEqual(sweep[500]["gap"], claim3["hc_gap"][3]
                                   if lattice is hc
                                   else claim3["sq_gap"][3], places=9)


if __name__ == "__main__":
    unittest.main()
