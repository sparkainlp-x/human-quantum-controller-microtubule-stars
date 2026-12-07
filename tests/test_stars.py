# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the stellar-style drive (stars.py)."""

import math
import unittest

from human_quantum_controller import stars as st


class TestDriveValue(unittest.TestCase):
    def test_zero_at_zero(self):
        self.assertAlmostEqual(st.drive_value(0), 0.0, places=12)

    def test_period_500_steps(self):
        # sin(2*pi*0.002*t): t=500 is one full period.
        self.assertAlmostEqual(st.drive_value(500), 0.0, places=9)
        self.assertAlmostEqual(st.drive_value(125), 1.0, places=9)
        self.assertAlmostEqual(st.drive_value(375), -1.0, places=9)

    def test_epsilon_scales_linearly(self):
        for eps in (0.0, 0.2, 0.6):
            self.assertAlmostEqual(
                st.drive_phase(125, eps), eps * 1.0, places=9)

    def test_negative_epsilon_rejected(self):
        with self.assertRaises(ValueError):
            st.drive_phase(0, -0.1)

    def test_frequency_unit_is_dimensionless(self):
        self.assertEqual(st.FREQUENCY_UNIT, "cycles/step")
        self.assertEqual(st.describe_drive()["period_steps"], 500)
        self.assertAlmostEqual(st.drive_period_steps(), 500.0, places=9)

    def test_drive_is_slow(self):
        # The drive changes by at most epsilon*2*pi*f per step:
        # at epsilon = 0.6 that is 0.0075 rad/step — slow.
        step = abs(st.drive_phase(1, 0.6) - st.drive_phase(0, 0.6))
        self.assertLess(step, 0.01)


if __name__ == "__main__":
    unittest.main()
