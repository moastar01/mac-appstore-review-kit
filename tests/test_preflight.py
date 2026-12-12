#!/usr/bin/env python3
"""Regression tests for preflight.py. Run: python3 tests/test_preflight.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PREFLIGHT = os.path.join(ROOT, "skills", "appstore-review", "scripts", "preflight.py")
FIX = tempfile.mkdtemp(prefix="preflight-fixtures-")
subprocess.run([sys.executable, os.path.join(HERE, "make_fixtures.py"), FIX], check=True, stdout=subprocess.DEVNULL)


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


def run(*args):
    p = subprocess.run([sys.executable, PREFLIGHT, *args, "--format", "json", "--lang", "en"], capture_output=True, text=True, env=fixture_env())
    data = json.loads(p.stdout)
    return p.returncode, data


def ids(data, level=None):
    return [f["id"] for f in data["findings"] if level is None or f["level"] == level]


class GoodInputs(unittest.TestCase):
    def test_good_mac_app_has_no_fail_or_warn(self):
        code, d = run(os.path.join(FIX, "GoodMac.app"))
        self.assertEqual(code, 0)
        self.assertEqual(d["summary"]["FAIL"], 0, ids(d, "FAIL"))
        self.assertEqual(d["summary"]["WARN"], 0, ids(d, "WARN"))
        self.assertIn("sandbox_ok", ids(d, "PASS"))

    def test_good_project_clean(self):
        code, d = run(os.path.join(FIX, "GoodProject"))
        self.assertEqual(code, 0, ids(d, "FAIL") + ids(d, "WARN"))
        self.assertEqual(d["summary"]["WARN"], 0, ids(d, "WARN"))

    def test_good_metadata_and_screens(self):
        code, d = run("--metadata", os.path.join(FIX, "metadata.good.json"), "--screenshots", os.path.join(FIX, "shots.good"))
        self.assertEqual(code, 0, ids(d, "FAIL"))
        self.assertEqual(d["summary"]["WARN"], 0, ids(d, "WARN"))


class BadMacApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code, cls.d = run(os.path.join(FIX, "BadMac.app"))
        cls.fail = ids(cls.d, "FAIL")
        cls.warn = ids(cls.d, "WARN")

    def test_exit_code(self):
        self.assertEqual(self.code, 1)

    def test_sandbox_and_nested(self):
        self.assertIn("sandbox_off", self.fail)
        self.assertIn("nested_sandbox", self.fail)
        self.assertIn("adhoc", self.fail)
        self.assertIn("unsigned", self.fail)

    def test_signing_and_profile(self):
        self.assertIn("cert_kind", self.fail)      # Developer ID on a MAS build
        self.assertIn("get_task_allow", self.fail)
        self.assertIn("profile", self.fail)

    def test_info_plist(self):
        for i in ("unresolved_var", "short_version_bad", "build_version_bad", "no_icon", "usage_empty", "sparkle"):
            self.assertIn(i, self.fail)
        for i in ("no_encryption_key", "no_category", "no_min_os"):
            self.assertIn(i, self.warn)

    def test_entitlements(self):
        self.assertIn("usage_missing_ent", self.fail)
        self.assertIn("temp_exception", self.warn)
        self.assertIn("risky_ent", self.warn)
        self.assertIn("cs_ent", self.warn)

    def test_privacy_manifest(self):
        for i in ("pm_bad_reason", "pm_bad_cat", "pm_no_reasons"):
            self.assertIn(i, self.fail)
        self.assertIn("pm_tracking_domains", self.warn)
        self.assertIn("pm_undeclared", self.warn)

    def test_binary_hints(self):
        self.assertIn("root", self.fail)
        self.assertIn("arch", self.warn)


class BadIpa(unittest.TestCase):
    def test_ipa(self):
        code, d = run(os.path.join(FIX, "BadPhone.ipa"))
        self.assertEqual(code, 1)
        f = ids(d, "FAIL")
        for i in ("usage_empty", "sdk_old", "get_task_allow", "profile", "pm_missing"):
            self.assertIn(i, f)
        self.assertEqual(d["platform"], "ios")
        self.assertIn("usage_wrong_platform", ids(d, "INFO"))


class BadProject(unittest.TestCase):
    def test_project(self):
        code, d = run(os.path.join(FIX, "BadProject"))
        self.assertEqual(code, 1)
        f, w = ids(d, "FAIL"), ids(d, "WARN")
        for i in ("short_version_bad", "sandbox_off", "sparkle", "icon_missing_1024"):
            self.assertIn(i, f)
        for i in ("abs_path", "hidden", "license_key", "placeholder", "usage_missing_api", "no_delete_account", "pm_missing", "pm_undeclared", "app_group_format"):
            self.assertIn(i, w)
        # microphone usage comes from INFOPLIST_KEY_* and must not be reported missing
        self.assertNotIn("NSMicrophoneUsageDescription", json.dumps([x for x in d["findings"] if x["id"] == "usage_missing_api"]))


class Metadata(unittest.TestCase):
    def test_bad_metadata(self):
        code, d = run("--metadata", os.path.join(FIX, "metadata.bad.json"), "--screenshots", os.path.join(FIX, "shots.bad"))
        self.assertEqual(code, 1)
        f, w = ids(d, "FAIL"), ids(d, "WARN")
        for i in ("meta_missing", "meta_url", "meta_len", "shot_size", "shot_alpha"):
            self.assertIn(i, f)
        for i in ("meta_price", "meta_platform", "meta_html", "meta_kw_short", "meta_ai_cn"):
            self.assertIn(i, w)
        kw = [x for x in d["findings"] if x["id"] == "meta_len" and "keywords" in x["title"]]
        self.assertTrue(kw and "bytes" in kw[0]["title"])


class SingleFiles(unittest.TestCase):
    def test_ios_plist(self):
        code, d = run(os.path.join(FIX, "ios-Info.plist"))
        self.assertEqual(d["platform"], "ios")
        self.assertIn("short_version_bad", ids(d, "FAIL"))
        self.assertIn("usage_short", ids(d, "WARN"))

    def test_broken(self):
        code, d = run(os.path.join(FIX, "broken.entitlements"))
        self.assertIn("parse_error", ids(d, "FAIL"))

    def test_chinese_output(self):
        p = subprocess.run([sys.executable, PREFLIGHT, os.path.join(FIX, "BadMac.app"), "--lang", "zh", "--format", "md"], capture_output=True, text=True, env=fixture_env())
        self.assertIn("未开启 App Sandbox", p.stdout)
        self.assertIn("| ✗ | FAIL |", p.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
