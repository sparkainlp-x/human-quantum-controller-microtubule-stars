# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the microtubule mapping copy (microtubule.py)."""

import unittest

from human_quantum_controller import microtubule as mt


class TestMapping(unittest.TestCase):
    def test_fixed_facts(self):
        self.assertEqual(mt.PROTOFILAMENTS, 13)
        self.assertEqual(mt.DIMER_NM, 8.0)

    def test_advances(self):
        self.assertEqual(mt.axial_advance_nm(6), 48.0)
        self.assertEqual(mt.helical_advance_nm(6), 24.0)
        self.assertEqual(mt.sideways_steps(6), 3)
        self.assertEqual(mt.helical_advance_nm(26), 104.0)

    def test_seam(self):
        self.assertEqual(mt.seam_crossings(mt.helical_path(6)), 0)
        self.assertEqual(mt.seam_crossings(mt.helical_path(26)), 1)

    def test_effective_turns(self):
        self.assertEqual(mt.effective_turns(mt.axial_path(6)), 0)
        self.assertEqual(mt.effective_turns(mt.helical_path(6)), 5)

    def test_describe_mapping(self):
        d = mt.describe_mapping()
        self.assertEqual(d["protofilaments"], 13)
        self.assertAlmostEqual(d["helical_wrap_fraction_6"], 3 / 13, places=12)


if __name__ == "__main__":
    unittest.main()
