#!/usr/bin/env python3
"""
One-command evaluation of the kit:

    python3 tests/run_eval.py            # human-readable summary
    python3 tests/run_eval.py --json     # machine-readable

It measures
  1. preflight.py on synthetic apps/projects (tests/eval/preflight_scenarios.json)
  2. rejection matching on synthetic App Review messages
       - tests/eval/rejections.json          (tuning set)
       - tests/eval/rejections_holdout.json  (written after tuning; unseen wording)
  3. rule-library integrity (fields, links, preflight codes, unique ids)
  4. robustness: odd or broken inputs must never crash preflight.py or explain.py

Exit code 0 when every scenario/integrity/robustness check passes and both
rejection sets score at least the thresholds below.
"""
import json
import os
import subprocess
import sys
import tempfile
import zipfile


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

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, "skills", "appstore-review", "scripts")
PREFLIGHT = os.path.join(SCRIPTS, "preflight.py")
EXPLAIN = os.path.join(SCRIPTS, "explain.py")
RULES = os.path.join(ROOT, "skills", "appstore-review", "data", "rules.json")
sys.path.insert(0, SCRIPTS)
import explain as E  # noqa: E402

THRESHOLD_TUNING = 0.95
THRESHOLD_HOLDOUT = 0.80
_FIX = None


def fixtures():
    global _FIX
    if _FIX is None:
        _FIX = tempfile.mkdtemp(prefix="asr-eval-")
        subprocess.run([sys.executable, os.path.join(HERE, "make_fixtures.py"), _FIX], check=True, stdout=subprocess.DEVNULL)
    return _FIX


def run_preflight(args):
    fx = fixtures()
    full = [a if a.startswith("--") else os.path.join(fx, a) for a in args]
    p = subprocess.run([sys.executable, PREFLIGHT, *full, "--format", "json", "--lang", "en"], capture_output=True, text=True, env=fixture_env())
    return p.returncode, json.loads(p.stdout)


def eval_preflight():
    with open(os.path.join(HERE, "eval", "preflight_scenarios.json"), encoding="utf-8") as f:
        sc = json.load(f)["scenarios"]
    out = []
    for s in sc:
        code, d = run_preflight(s["args"])
        found = {i["id"] for i in d["findings"]}
        fails = sum(1 for i in d["findings"] if i["level"] == "FAIL")
        warns = sum(1 for i in d["findings"] if i["level"] == "WARN")
        problems = []
        missing = [e for e in s.get("expect", []) if e not in found]
        if missing:
            problems.append("missing " + ",".join(missing))
        if "max_fail" in s and fails > s["max_fail"]:
            problems.append("FAIL %d > %d" % (fails, s["max_fail"]))
        if "max_warn" in s and warns > s["max_warn"]:
            problems.append("WARN %d > %d" % (warns, s["max_warn"]))
        if "min_fail" in s and fails < s["min_fail"]:
            problems.append("FAIL %d < %d" % (fails, s["min_fail"]))
        if "exit" in s and code != s["exit"]:
            problems.append("exit %d != %d" % (code, s["exit"]))
        out.append({"id": s["id"], "ok": not problems, "problems": problems, "fail": fails, "warn": warns})
    return out


def eval_rejections(name):
    with open(os.path.join(HERE, "eval", name), encoding="utf-8") as f:
        samples = json.load(f)["samples"]
    rules = E.load_rules()
    out = []
    for s in samples:
        m = E.match(s["text"], rules)
        got = [x["rule"]["id"] for x in m]
        kind = E.refine_kind(E.classify(s["text"]), m)
        types = s["expect_type"].split("|")
        type_ok = kind in types or ("unknown" in types and kind in ("unknown", "upload"))
        rules_ok = all(e in got for e in s["expect"])
        out.append({"id": s["id"], "ok": type_ok and rules_ok, "type_ok": type_ok, "rules_ok": rules_ok,
                    "top1": bool(got) and got[0] == s["expect"][0], "got": got, "kind": kind,
                    "extra": len([g for g in got if g not in s["expect"]])})
    return out


def eval_integrity():
    with open(RULES, encoding="utf-8") as f:
        data = json.load(f)
    rules = data["rules"]
    problems = []
    ids = [r["id"] for r in rules]
    if len(ids) != len(set(ids)):
        problems.append("duplicate rule ids")
    if data.get("count") != len(rules):
        problems.append("count field %s != %d" % (data.get("count"), len(rules)))
    sys.path.insert(0, SCRIPTS)
    import preflight as P
    for r in rules:
        for k in ("title", "summary", "check", "fix"):
            if not (r.get(k, {}).get("en") and r.get(k, {}).get("zh")):
                problems.append("%s: %s missing en/zh" % (r["id"], k))
        if not r.get("signs"):
            problems.append("%s: no signs" % r["id"])
        if not str(r.get("url", "")).startswith("https://"):
            problems.append("%s: bad url" % r["id"])
        if r.get("guideline") and "/app-store/review/guidelines/#" not in r["url"]:
            problems.append("%s: guideline rule must link to the guidelines page" % r["id"])
        for c in r.get("preflight", []):
            if c not in P.M:
                problems.append("%s: unknown preflight code %s" % (r["id"], c))
        if r.get("fix_in") not in ("build", "app_store_connect", "account", "reply"):
            problems.append("%s: fix_in" % r["id"])
    return {"rules": len(rules), "guideline_numbers": len({E.base_of(r["guideline"].split("-")[0]) for r in rules if r.get("guideline")}),
            "macos": sum("macos" in r["platforms"] for r in rules), "ios": sum("ios" in r["platforms"] for r in rules),
            "linked_to_preflight": sum(bool(r.get("preflight")) for r in rules), "problems": problems}


def eval_robustness():
    """Odd inputs: the tools must exit with 0/1/2 and never print a traceback."""
    d = tempfile.mkdtemp(prefix="asr-robust-")
    os.makedirs(os.path.join(d, "Empty"))
    os.makedirs(os.path.join(d, "Junk.app", "Contents", "MacOS"))
    with open(os.path.join(d, "Junk.app", "Contents", "MacOS", "Junk"), "wb") as f:
        f.write(os.urandom(4000))
    with open(os.path.join(d, "Junk.app", "Contents", "Info.plist"), "wb") as f:
        f.write(b"<plist><dict><key>CFBundleExecutable</key><integer>5</integer></dict></plist>")
    with open(os.path.join(d, "NotZip.ipa"), "w") as f:
        f.write("hello")
    with zipfile.ZipFile(os.path.join(d, "NoApp.ipa"), "w") as z:
        z.writestr("readme.txt", "x")
    with open(os.path.join(d, "bad.json"), "w") as f:
        f.write("[1, 2, 3]")
    with open(os.path.join(d, "types.json"), "w") as f:
        f.write('{"supportUrl": 5, "locales": {"en-US": {"name": 7, "keywords": ["x"]}}}')
    with open(os.path.join(d, "PrivacyInfo.xcprivacy"), "w") as f:
        f.write('<?xml version="1.0"?><plist><dict><key>NSPrivacyAccessedAPITypes</key><string>x</string></dict></plist>')
    with open(os.path.join(d, "Info.plist"), "wb") as f:
        f.write(os.urandom(300))
    with open(os.path.join(d, "binary.txt"), "wb") as f:
        f.write(os.urandom(500))
    with open(os.path.join(d, "empty.txt"), "w") as f:
        f.write("   ")
    cases = [
        [PREFLIGHT, os.path.join(d, "does-not-exist")],
        [PREFLIGHT, os.path.join(d, "Empty")],
        [PREFLIGHT, os.path.join(d, "Junk.app")],
        [PREFLIGHT, os.path.join(d, "NotZip.ipa")],
        [PREFLIGHT, os.path.join(d, "NoApp.ipa")],
        [PREFLIGHT, "--metadata", os.path.join(d, "bad.json")],
        [PREFLIGHT, "--metadata", os.path.join(d, "types.json")],
        [PREFLIGHT, "--metadata", os.path.join(d, "missing.json")],
        [PREFLIGHT, "--screenshots", os.path.join(d, "Empty")],
        [PREFLIGHT, os.path.join(d, "PrivacyInfo.xcprivacy")],
        [PREFLIGHT, os.path.join(d, "Info.plist")],
        [PREFLIGHT],
        [EXPLAIN, os.path.join(d, "binary.txt")],
        [EXPLAIN, os.path.join(d, "empty.txt")],
        [EXPLAIN, os.path.join(d, "missing.txt")],
        [EXPLAIN, "--rule", "9.9.9"],
        [EXPLAIN, "--search", "zzzz-no-match"],
        [EXPLAIN],
    ]
    out = []
    for c in cases:
        p = subprocess.run([sys.executable, *c], capture_output=True, text=True)
        crashed = "Traceback" in p.stderr or "Traceback" in p.stdout or p.returncode not in (0, 1, 2)
        out.append({"case": " ".join(os.path.basename(x) if os.sep in x else x for x in c), "ok": not crashed, "exit": p.returncode})
    return out


def rate(rows):
    return sum(r["ok"] for r in rows) / float(len(rows)) if rows else 1.0


def main():
    pf = eval_preflight()
    tune = eval_rejections("rejections.json")
    hold = eval_rejections("rejections_holdout.json")
    integ = eval_integrity()
    rob = eval_robustness()
    res = {
        "preflight": {"passed": sum(r["ok"] for r in pf), "total": len(pf), "rows": pf},
        "rejections_tuning": {"passed": sum(r["ok"] for r in tune), "total": len(tune), "top1": sum(r["top1"] for r in tune), "extra_matches": sum(r["extra"] for r in tune), "rows": tune},
        "rejections_holdout": {"passed": sum(r["ok"] for r in hold), "total": len(hold), "top1": sum(r["top1"] for r in hold), "extra_matches": sum(r["extra"] for r in hold), "rows": hold},
        "rules": integ,
        "robustness": {"passed": sum(r["ok"] for r in rob), "total": len(rob), "rows": rob},
    }
    ok = (rate(pf) == 1.0 and rate(rob) == 1.0 and not integ["problems"]
          and rate(tune) >= THRESHOLD_TUNING and rate(hold) >= THRESHOLD_HOLDOUT)
    res["ok"] = ok
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if ok else 1
    def line(name, part):
        print("%-34s %3d / %-3d  %5.1f%%" % (name, part["passed"], part["total"], 100.0 * part["passed"] / part["total"]))
    print("appstore-review evaluation")
    print("-" * 56)
    line("preflight scenarios", res["preflight"])
    line("rejection matching (tuning set)", res["rejections_tuning"])
    line("rejection matching (held-out set)", res["rejections_holdout"])
    line("robustness (odd inputs, no crash)", res["robustness"])
    print("%-34s %d rules, %d guideline numbers, %d macOS / %d iOS, %d linked to preflight checks" % (
        "rule library", integ["rules"], integ["guideline_numbers"], integ["macos"], integ["ios"], integ["linked_to_preflight"]))
    print("%-34s %s" % ("rule library integrity", "OK" if not integ["problems"] else "%d problem(s)" % len(integ["problems"])))
    print("-" * 56)
    for part in ("preflight", "rejections_tuning", "rejections_holdout", "robustness"):
        for r in res[part]["rows"]:
            if not r["ok"]:
                print("MISS", part, r.get("id") or r.get("case"), r.get("problems") or r.get("got") or r.get("exit"), r.get("kind", ""))
    for p in integ["problems"][:20]:
        print("RULE", p)
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
