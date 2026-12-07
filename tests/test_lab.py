# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the claim runner (lab.py): all claims pass, none moved."""

import unittest

from human_quantum_controller import lab


class TestClaims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = lab.evaluate_all()
        cls.by_id = {r["id"]: r for r in cls.results}

    def test_ten_claims_nine_pass_one_honest_fail(self):
        # v0.1.1: claims (1)–(8) and (10) pass; claim (9) FAILS —
        # the strict lag-plus-gating hypothesis is falsified by the
        # frozen run, exactly as the pilot pointed. The FAIL is the
        # result, recorded, not hidden.
        self.assertEqual(len(self.results), 10)
        for r in self.results:
            if r["id"] == "(9)":
                self.assertEqual(r["verdict"], "FAIL", msg=r["id"])
            else:
                self.assertEqual(r["verdict"], "PASS", msg=r["id"])

    def test_gain_sweep_wiring(self):
        # The kappa sweep helper at kappa = 0.8, lagged, equals the
        # v0.1.0 point estimate (claim (3) gaps) exactly.
        r7 = self.by_id["(7)"]
        r3 = self.by_id["(3)"]
        self.assertAlmostEqual(r7["hc_gap"][0.8][3], r3["hc_gap"][3],
                               places=9)
        self.assertAlmostEqual(r7["sq_gap"][0.8][3], r3["sq_gap"][3],
                               places=9)
        self.assertTrue(r7["wiring_ok"])

    def test_baseline_reproduces_bee_numbers(self):
        r = self.by_id["(1)"]
        self.assertAlmostEqual(r["hc_mean_v"], 0.8767, places=3)
        self.assertAlmostEqual(r["sq_mean_v"], 0.709, places=3)
        self.assertEqual(r["hc_dwell"], 1.0)
        self.assertEqual(r["sq_dwell"], 0.0)

    def test_drive_directions(self):
        r = self.by_id["(2)"]
        self.assertTrue(all(b < a for a, b in
                            zip(r["hc_dwell"], r["hc_dwell"][1:])))
        self.assertTrue(all(b < a for a, b in
                            zip(r["sq_mean_v"], r["sq_mean_v"][1:])))

    def test_control_gaps_grow(self):
        r = self.by_id["(3)"]
        self.assertTrue(all(b >= a for a, b in
                            zip(r["hc_gap"], r["hc_gap"][1:])))
        self.assertTrue(all(b >= a for a, b in
                            zip(r["sq_gap"], r["sq_gap"][1:])))
        self.assertLess(r["null_mean_v"], 0.15)

    def test_report_mentions_honest_limits(self):
        text = lab.report(self.results)
        self.assertIn("9/10 claims pass", text)
        self.assertIn("No claim about consciousness", text)
        self.assertIn("falsified", text)


if __name__ == "__main__":
    unittest.main()
