#!/usr/bin/env python3
"""Tests for explain.py (rejection parser, rule lookup, reply drafts)."""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
EXPLAIN = os.path.join(os.path.dirname(HERE), "skills", "appstore-review", "scripts", "explain.py")

SAMPLE = """Guideline 2.4.5(vii) - Performance

Your app includes an update mechanism that bypasses the Mac App Store (Sparkle)."""


def run(*args, stdin=None):
    p = subprocess.run([sys.executable, EXPLAIN, *args], input=stdin, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


class Explain(unittest.TestCase):
    def test_json_output_has_match_and_both_replies(self):
        code, out, _ = run("--text", SAMPLE, "--format", "json")
        self.assertEqual(code, 0)
        d = json.loads(out)
        self.assertEqual(d["matches"][0]["id"], "2.4.5(vii)")
        self.assertEqual(d["type"], "binary")
        self.assertIn("Guideline 2.4.5(vii)", d["reply"]["en"])
        self.assertIn("审核指南 2.4.5(vii)", d["reply"]["zh"])

    def test_stdin_and_chinese_output(self):
        code, out, _ = run("-", "--lang", "zh", stdin=SAMPLE)
        self.assertEqual(code, 0)
        self.assertIn("自带更新机制", out)
        self.assertIn("回复草稿", out)

    def test_app_name_and_version_fill_the_draft(self):
        _, out, _ = run("--text", SAMPLE, "--app", "Demo Notes", "--app-version", "1.2.0 (42)", "--format", "json")
        d = json.loads(out)
        self.assertIn("Demo Notes", d["reply"]["en"])
        self.assertIn("1.2.0 (42)", d["reply"]["en"])

    def test_rule_lookup(self):
        code, out, _ = run("--rule", "2.4.5", "--lang", "en")
        self.assertEqual(code, 0)
        for sub in ("(i)", "(iii)", "(vii)"):
            self.assertIn("2.4.5" + sub, out)

    def test_search_chinese(self):
        code, out, _ = run("--search", "沙盒", "--lang", "zh")
        self.assertEqual(code, 0)
        self.assertIn("2.4.5(i)", out)

    def test_empty_input_is_friendly(self):
        code, _, err = run("--text", "   ")
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)

    def test_metadata_only_issue_detected(self):
        _, out, _ = run("--text", "Guideline 2.3.10 - Performance - Accurate Metadata\n\nYour description mentions Android.", "--format", "json")
        self.assertEqual(json.loads(out)["type"], "metadata")


if __name__ == "__main__":
    unittest.main()
