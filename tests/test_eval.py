#!/usr/bin/env python3
"""The evaluation suite as unit tests. Run all tests from the repo root with:  python3 -m unittest"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_eval as R  # noqa: E402


class Evaluation(unittest.TestCase):
    def test_preflight_scenarios(self):
        bad = [r for r in R.eval_preflight() if not r["ok"]]
        self.assertEqual(bad, [])

    def test_rejection_tuning_set(self):
        rows = R.eval_rejections("rejections.json")
        self.assertGreaterEqual(R.rate(rows), R.THRESHOLD_TUNING, [r for r in rows if not r["ok"]])

    def test_rejection_holdout_set(self):
        rows = R.eval_rejections("rejections_holdout.json")
        self.assertGreaterEqual(R.rate(rows), R.THRESHOLD_HOLDOUT, [r for r in rows if not r["ok"]])

    def test_rule_library_integrity(self):
        res = R.eval_integrity()
        self.assertEqual(res["problems"], [])
        self.assertGreaterEqual(res["rules"], 150)

    def test_odd_inputs_never_crash(self):
        bad = [r for r in R.eval_robustness() if not r["ok"]]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
