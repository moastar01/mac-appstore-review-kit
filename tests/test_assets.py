#!/usr/bin/env python3
"""Tests for the --top option and for the README assets (animation, cover image)."""
import os
import re
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
def fixture_env():
    """Environment for running preflight on the synthetic fixtures.

    The fixtures carry structurally valid but fake code signatures, so on macOS
    `codesign --verify` would reject them and add a codesign_fail FAIL that the
    fixtures were never meant to exercise. Hiding codesign from PATH makes
    preflight report codesign_skip, the same as on Linux/Windows.
    """
    env = dict(os.environ)
    exe = "codesign.exe" if os.name == "nt" else "codesign"
    env["PATH"] = os.pathsep.join(
        p for p in env.get("PATH", "").split(os.pathsep)
        if p and not os.path.isfile(os.path.join(p, exe)))
    return env

ROOT = os.path.dirname(HERE)
PREFLIGHT = os.path.join(ROOT, "skills", "appstore-review", "scripts", "preflight.py")
ASSETS = os.path.join(ROOT, "assets")


class TopOption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = tempfile.mkdtemp(prefix="preflight-top-")
        subprocess.run([sys.executable, os.path.join(HERE, "make_fixtures.py"), cls.fx], check=True, stdout=subprocess.DEVNULL)

        cls.app = os.path.join(cls.fx, "BadMac.app")

    def run_pf(self, *args):
        p = subprocess.run([sys.executable, PREFLIGHT, self.app, "--lang", "en", *args], capture_output=True, text=True, env=fixture_env())
        return p.returncode, p.stdout

    def test_top_shows_n_findings_but_counts_everything(self):
        code, out = self.run_pf("--top", "2")
        self.assertEqual(code, 1)  # exit code does not depend on --top
        self.assertEqual(len(re.findall(r"^. (FAIL|WARN|INFO|PASS|SKIP)", out, re.M)), 2)
        self.assertIn("more findings not shown", out)
        full = self.run_pf()[1]
        self.assertEqual(re.search(r"Result: .*", out).group(0), re.search(r"Result: .*", full).group(0))

    def test_top_is_ignored_for_json(self):
        a = self.run_pf("--format", "json")[1]
        b = self.run_pf("--format", "json", "--top", "1")[1]
        self.assertEqual(a, b)


class Assets(unittest.TestCase):
    def test_social_preview_is_1280x640_png(self):
        p = os.path.join(ASSETS, "social-preview.png")
        with open(p, "rb") as f:
            head = f.read(24)
        self.assertEqual(head[:8], b"\x89PNG\r\n\x1a\n")
        w, h = struct.unpack(">II", head[16:24])
        self.assertEqual((w, h), (1280, 640))
        self.assertLess(os.path.getsize(p), 1024 * 1024)  # GitHub limit for the social preview is 1 MB

    def test_animations_exist_and_are_small(self):
        for name in ("demo.gif", "demo.zh-CN.gif", "demo.mp4", "demo.zh-CN.mp4"):
            p = os.path.join(ASSETS, name)
            self.assertTrue(os.path.isfile(p), name)
            self.assertLess(os.path.getsize(p), 5 * 1024 * 1024, name)
        with open(os.path.join(ASSETS, "demo.gif"), "rb") as f:
            self.assertEqual(f.read(6), b"GIF89a")

    def test_readmes_embed_the_matching_animation(self):
        for readme, gif in (("README.md", "assets/demo.gif"), ("README.zh-CN.md", "assets/demo.zh-CN.gif")):
            with open(os.path.join(ROOT, readme), encoding="utf-8") as f:
                head = f.read(2500)
            self.assertIn(gif, head, readme)

    def test_social_preview_numbers_match_rules(self):
        # the cover is drawn from rules.json by assets/demo/make_social_preview.py; keep the script honest
        with open(os.path.join(ASSETS, "demo", "make_social_preview.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertIn("rules.json", src)
        self.assertNotRegex(src, r"\b181\b")  # no hard-coded numbers


if __name__ == "__main__":
    unittest.main()
