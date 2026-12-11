#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
explain.py - understand an App Review rejection and draft a reply.

  python3 explain.py rejection.txt            # paste Apple's message into a file
  pbpaste | python3 explain.py -              # macOS: read the clipboard
  python3 explain.py --text "Guideline 2.1 - Performance ..."
  python3 explain.py --rule 2.4.5             # look up a guideline
  python3 explain.py --search sandbox         # search the rule library

Exit codes: 0 = done (even if nothing matched), 2 = bad input / usage.
Zero dependencies (Python 3.8+). MIT (c) 2026 moastar. Not affiliated with Apple.
"""
import argparse
import json
import os
import re
import sys

VERSION = "0.2.1"
HERE = os.path.dirname(os.path.realpath(__file__))
RULES_PATH = os.path.join(HERE, "..", "data", "rules.json")
GL = "https://developer.apple.com/app-store/review/guidelines/"
REPLY_HELP = "https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/reply-to-app-review-messages"


def load_rules(path=RULES_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)["rules"]


# ---------------------------------------------------------------- parsing
REF_RE = re.compile(
    r"(?:guideline|guidelines|准则|指南|审核指南|条款)\s*[:：]?\s*"
    r"(\d(?:\.\d{1,2}){0,2})"
    r"(?:\s*\(\s*([a-z]|[ivx]{1,4})\s*\))?",
    re.I)
ITMS_RE = re.compile(r"ITMS-\d{5}")
KEY_RE = re.compile(r"\b(NS[A-Za-z]+UsageDescription|com\.apple\.[a-z0-9.\-]+|NSPrivacyAccessedAPICategory[A-Za-z]+|ITSAppUsesNonExemptEncryption|LSApplicationCategoryType)\b")


def norm_ref(num, sub):
    num = num.rstrip(".")
    return num + ("(%s)" % sub.lower() if sub else "")


def find_refs(text):
    """Return [(ref, start, end)] for each explicit guideline mention."""
    out = []
    for m in REF_RE.finditer(text):
        out.append((norm_ref(m.group(1), m.group(2)), m.start(), m.end()))
    return out


def sign_hits(rule, low):
    hits = []
    for s in rule.get("signs", []):
        sl = s.lower()
        if len(sl) <= 4 and re.search(r"[a-z]", sl):
            if re.search(r"(?<![a-z0-9])" + re.escape(sl) + r"(?![a-z0-9])", low):
                hits.append(s)
        elif sl in low:
            hits.append(s)
    return hits


def score(hits):
    return sum(2 if (len(h) >= 9 or " " in h) else 1 for h in hits)


def base_of(ref):
    return re.sub(r"\(.*$", "", ref or "")


def gpart(g):
    """'2.1(a)-demo' -> '2.1(a)'"""
    return (g or "").split("-")[0]


def candidates_for(ref, rules):
    """Rules that belong to a cited guideline. Returns (preferred, others)."""
    b = base_of(ref)
    if b.endswith(".0"):
        b = b[:-2]
    pref, other = [], []
    for r in rules:
        g = gpart(r.get("guideline"))
        rg = r.get("related_guideline") or ""
        if g:
            gb = base_of(g)
            if gb.endswith(".0"):
                gb = gb[:-2]
            if gb == b or (gb.startswith(b + ".") and "(" not in ref):
                (pref if (g == ref or ("(" not in ref and gb == b)) else other).append(r)
                continue
        if rg and base_of(rg) == b:
            other.append(r)
    return pref, other


def classify(text):
    low = text.lower()
    if "information needed" in low or "need additional information" in low or "需要更多信息" in text or "需要补充信息" in text:
        return "info"
    if "metadata rejected" in low or "metadata only" in low or "元数据被拒" in text:
        return "metadata"
    if ITMS_RE.search(text) or "upload" in low and "invalid" in low:
        return "upload"
    if find_refs(text):
        return "binary"
    return "unknown"


def match(text, rules, top=3):
    """Return a list of findings: dict(rule, ref, confidence, hits, explicit)."""
    low = text.lower()
    refs = find_refs(text)
    results, used = [], set()
    if refs:
        # split the message into blocks that start at each guideline mention
        for i, (ref, s, _e) in enumerate(refs):
            end = refs[i + 1][1] if i + 1 < len(refs) else len(text)
            block = text[s:end].lower()
            pref, other = candidates_for(ref, rules)
            pool = pref + other
            if not pool:
                continue

            def sc_of(k, r):
                s_ = score(sign_hits(r, block))
                if r in pref:
                    s_ += 1
                if r.get("guideline") == ref:
                    s_ += 1
                return (s_, -k, r)
            scored = sorted((sc_of(k, r) for k, r in enumerate(pool)), key=lambda x: (x[0], x[1]), reverse=True)
            best_s, _, best = scored[0]
            if best["id"] in used:
                continue
            used.add(best["id"])
            results.append({"rule": best, "ref": ref, "explicit": True, "confidence": "high" if best_s >= 3 else "medium", "hits": sign_hits(best, block)})
            # a second issue under the same guideline (e.g. 5.1.1 privacy policy + purpose strings)
            if len(scored) > 1 and scored[1][0] >= 5 and scored[1][2]["id"] not in used:
                r2 = scored[1][2]
                used.add(r2["id"])
                results.append({"rule": r2, "ref": ref, "explicit": True, "confidence": "medium", "hits": sign_hits(r2, block)})
    # keyword matches over the whole text (always for messages without a guideline number)
    scored = []
    for r in rules:
        if r["id"] in used:
            continue
        h = sign_hits(r, low)
        sc = score(h)
        if sc >= 3 or (sc >= 2 and len(h) >= 2):
            scored.append((sc, r, h))
    scored.sort(key=lambda x: -x[0])
    limit = top if not results else 1
    for sc, r, h in scored[:limit]:
        if results and sc < 5:
            break
        results.append({"rule": r, "ref": r.get("guideline") or r.get("related_guideline") or "", "explicit": False, "confidence": "medium" if sc >= 5 else "low", "hits": h})
    return results


# ---------------------------------------------------------------- output
NEXT = {
    "binary": ("Binary rejection: fix the app, upload a NEW build with a higher build number, reply in App Store Connect, then resubmit.",
               "二进制被拒：需要修改 App，上传构建号更高的新构建，在 App Store Connect 回复后重新提交。"),
    "metadata": ("Metadata rejection: fix the App Store Connect fields (text, screenshots, URLs). No new build is needed; reply and resubmit.",
                 "元数据被拒：只需修改 App Store Connect 里的文字、截图、链接等，不需要新构建；回复后重新提交。"),
    "info": ("Information needed: answer the questions in App Store Connect. Usually no new build is needed.",
             "需要补充信息：在 App Store Connect 回答审核员的问题，通常不需要新构建。"),
    "upload": ("Upload/processing issue: fix the build or Info.plist and upload again; no reply to App Review is needed.",
               "上传/处理问题：修复构建或 Info.plist 后重新上传，不需要回复审核员。"),
    "unknown": ("Could not tell the rejection type. Paste the full message including the 'Guideline x.y' line for a better result.",
                "无法判断被拒类型。请粘贴包含“Guideline x.y”那一行的完整内容，结果会更准。"),
}


def t(d, zh):
    return d["zh"] if zh else d["en"]


def draft_reply(kind, found, app, version, zh_only=False):
    en, zh = [], []
    app_en = app or "<app name>"
    ver = version or "<version> (<build>)"
    if kind == "info":
        en += ["Hello,", "", "Thank you for reviewing %s. Here are the answers to your questions:" % app_en, ""]
        zh += ["您好：", "", "感谢审核 %s。以下是对您问题的回复：" % (app or "<App 名称>"), ""]
        en += ["1. <question 1, restated> - <answer>", "2. <question 2, restated> - <answer>", "",
               "A screen recording of the flow on a real device: <link>.", "Demo account: <user> / <password> (valid until <date>)."]
        zh += ["1. <问题 1> —— <回答>", "2. <问题 2> —— <回答>", "", "真机操作录屏：<链接>。", "演示账号：<账号> / <密码>（有效期至 <日期>）。"]
    else:
        lead_en = "We have addressed the issues in %s:" % ver if kind != "metadata" else "We have updated the metadata in App Store Connect (no new build was needed):"
        lead_zh = "我们已在 %s 中处理了以下问题：" % (version or "<版本号>（<构建号>）") if kind != "metadata" else "我们已在 App Store Connect 中更新了元数据（无需新构建）："
        en += ["Hello App Review Team,", "", "Thank you for reviewing %s. %s" % (app_en, lead_en), ""]
        zh += ["您好，App Review 团队：", "", "感谢审核 %s。%s" % (app or "<App 名称>", lead_zh), ""]
        if not found:
            found = [None]
        for f in found:
            if f is None:
                en += ["Guideline <x.y.z> - <short title>"]
                zh += ["审核指南 <x.y.z>：<简要标题>"]
            else:
                r = f["rule"]
                g = f["ref"] or r.get("guideline") or r.get("related_guideline") or ""
                en += ["Guideline %s - %s" % (g, r["title"]["en"]) if g else r["title"]["en"]]
                zh += ["审核指南 %s：%s" % (g, r["title"]["zh"]) if g else r["title"]["zh"]]
            en += ["- Change: <what you changed and where - write what you actually did>",
                   "- How to verify: <steps: open X > click Y>", ""]
            zh += ["- 修改：<写清你实际改了什么、在哪里>", "- 验证方式：<步骤：打开 X > 点击 Y>", ""]
        en += ["We have also updated the Review Notes. Please let us know if anything else is needed."]
        zh += ["审核备注已同步更新。如需其他信息，请随时告知。"]
    en += ["", "Best regards,", "<your name>"]
    zh += ["", "此致", "<署名>"]
    return "\n".join(en), "\n".join(zh)


def render_rule(r, zh, lines, idx=None, extra=None):
    head = ("%d. " % idx if idx else "") + ("[%s] " % (r.get("guideline") or r.get("related_guideline") or r["id"])) + t(r["title"], zh)
    lines.append(head)
    if extra:
        lines.append("   " + extra)
    lines.append(("   含义：" if zh else "   What it means: ") + t(r["summary"], zh))
    lines.append(("   怎么查：" if zh else "   How to check: ") + t(r["check"], zh))
    lines.append(("   怎么改：" if zh else "   How to fix: ") + t(r["fix"], zh))
    if r.get("preflight"):
        lines.append(("   脚本检查项：" if zh else "   preflight.py checks: ") + ", ".join(r["preflight"]))
    lines.append("   ↗ " + r["url"])
    for d in r.get("docs", []):
        if d != r["url"]:
            lines.append("   ↗ " + d)
    lines.append("")


def refine_kind(kind, found):
    """A cited-guideline message whose issues can all be fixed in App Store Connect is a metadata rejection."""
    if kind == "binary" and found and all(f["rule"].get("fix_in") == "app_store_connect" for f in found):
        return "metadata"
    return kind


def explain_text(text, rules, zh, fmt, app=None, version=None):
    found = match(text, rules)
    kind = refine_kind(classify(text), found)
    keys = sorted(set(KEY_RE.findall(text)))
    itms = sorted(set(ITMS_RE.findall(text)))
    reply_en, reply_zh = draft_reply(kind if kind != "unknown" else "binary", found, app, version)
    if fmt == "json":
        return json.dumps({"tool": "explain.py", "version": VERSION, "type": kind,
                           "next_step": {"en": NEXT[kind][0], "zh": NEXT[kind][1]},
                           "matches": [{"id": f["rule"]["id"], "guideline": f["ref"], "confidence": f["confidence"], "explicit": f["explicit"], "matched_words": f["hits"], "rule": f["rule"]} for f in found],
                           "mentioned_keys": keys, "itms_codes": itms,
                           "reply": {"en": reply_en, "zh": reply_zh}}, ensure_ascii=False, indent=2)
    L = []
    L.append("== 被拒内容解读 ==" if zh else "== Rejection explained ==")
    L.append(("类型：" if zh else "Type: ") + {"binary": "二进制被拒" if zh else "binary rejection", "metadata": "元数据被拒" if zh else "metadata rejection", "info": "需要补充信息" if zh else "information needed", "upload": "上传问题" if zh else "upload issue", "unknown": "未知" if zh else "unknown"}[kind])
    L.append(("下一步：" if zh else "Next step: ") + NEXT[kind][1 if zh else 0])
    if keys or itms:
        L.append(("提到的键/代码：" if zh else "Mentioned keys/codes: ") + ", ".join(itms + keys))
    L.append("")
    if not found:
        L.append("没有匹配到规则。请粘贴完整的被拒内容（包括“Guideline x.y”那一行），或用 --search 关键词 搜索规则库。" if zh else "No rule matched. Paste the complete message (including the 'Guideline x.y' line), or try --search <word>.")
        L.append("")
    for i, f in enumerate(found, 1):
        conf = {"high": "高" if zh else "high", "medium": "中" if zh else "medium", "low": "低" if zh else "low"}[f["confidence"]]
        why = ("消息中明确写了 Guideline %s" % f["ref"] if zh else "message names Guideline %s" % f["ref"]) if f["explicit"] else ("根据关键词推断" if zh else "inferred from wording")
        if f["hits"]:
            why += ("；命中：" if zh else "; matched: ") + ", ".join(f["hits"][:5])
        render_rule(f["rule"], zh, L, i, ("可信度：%s（%s）" if zh else "Confidence: %s (%s)") % (conf, why))
    L.append("== 回复草稿（英文，建议提交这一版） ==" if zh else "== Reply draft (English) ==")
    L.append(reply_en)
    L.append("")
    L.append("== 回复草稿（中文，方便你核对内容） ==" if zh else "== Reply draft (Chinese) ==")
    L.append(reply_zh)
    L.append("")
    L.append(("回复前先真的改好；把 <尖括号> 换成实际内容。回复说明：" if zh else "Fix first, then replace every <placeholder>. How replies work: ") + REPLY_HELP)
    out = "\n".join(L)
    if fmt == "md":
        out = "~~~text\n" + out + "\n~~~"
    return out


def lookup(rules, ref):
    ref = ref.strip()
    m = REF_RE.match("guideline " + ref)
    pref, other = candidates_for(norm_ref(*m.groups()) if m else ref, rules)
    return pref + other


def search(rules, word):
    w = word.lower()
    hits = []
    for r in rules:
        blob = json.dumps(r, ensure_ascii=False).lower()
        if w in blob:
            hits.append((0 if w in (r["title"]["en"] + r["title"]["zh"]).lower() else 1, r))
    return [r for _, r in sorted(hits, key=lambda x: x[0])]


EPILOG = """examples:
  python3 explain.py rejection.txt --lang zh
  pbpaste | python3 explain.py - --app "My App" --app-version "1.2.0 (42)"
  python3 explain.py --rule 2.4.5
  python3 explain.py --search 沙盒

exit codes:
  0  finished (also when nothing matched)
  2  bad input or usage (file missing, empty text, unknown option)
"""


def main(argv=None):
    ap = argparse.ArgumentParser(prog="explain.py", description="Explain an App Review rejection, look up guidelines, and draft a Resolution Center reply (English + 中文).", epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="text file with Apple's message, or - for stdin")
    ap.add_argument("--text", help="the message as a string")
    ap.add_argument("--rule", help="show rules for a guideline number, e.g. 2.4.5 or 5.1.1(v)")
    ap.add_argument("--search", help="search the rule library (English or 中文)")
    ap.add_argument("--app", help="app name for the reply draft")
    ap.add_argument("--app-version", help="version and build for the reply draft, e.g. '1.2.0 (42)'")
    ap.add_argument("--lang", choices=["en", "zh"])
    ap.add_argument("--format", choices=["text", "md", "json"], default="text")
    ap.add_argument("--rules", default=RULES_PATH, help=argparse.SUPPRESS)
    ap.add_argument("--version", action="version", version=VERSION)
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    zh = (a.lang or ("zh" if os.environ.get("LANG", "").lower().startswith("zh") else "en")) == "zh"
    try:
        rules = load_rules(a.rules)
    except (OSError, ValueError, KeyError) as e:
        print(("找不到或无法读取规则库 %s：%s" if zh else "Cannot read the rule library %s: %s") % (a.rules, e), file=sys.stderr)
        return 2
    if a.rule:
        found = lookup(rules, a.rule)
        if not found:
            print(("没有 %s 对应的规则。条款号示例：2.1、2.4.5、5.1.1(v)。" if zh else "No rule for %s. Examples: 2.1, 2.4.5, 5.1.1(v).") % a.rule)
            return 0
        if a.format == "json":
            print(json.dumps(found, ensure_ascii=False, indent=2))
            return 0
        L = []
        for i, r in enumerate(found, 1):
            render_rule(r, zh, L, i)
        print("\n".join(L).rstrip())
        return 0
    if a.search:
        found = search(rules, a.search)
        if a.format == "json":
            print(json.dumps(found, ensure_ascii=False, indent=2))
            return 0
        if not found:
            print("没有匹配结果。" if zh else "No matches.")
            return 0
        for r in found[:25]:
            print("[%s] %s  (%s)" % (r.get("guideline") or r["id"], t(r["title"], zh), r["id"]))
        if len(found) > 25:
            print("... +%d" % (len(found) - 25))
        return 0
    text = a.text
    if text is None and a.file:
        try:
            if a.file == "-":
                text = sys.stdin.read()
            else:
                with open(a.file, "rb") as f:
                    raw = f.read()
                text = raw.decode("utf-8", errors="replace")
        except OSError as e:
            print(("无法读取 %s：%s" if zh else "Cannot read %s: %s") % (a.file, e), file=sys.stderr)
            return 2
    if text is None:
        ap.print_help(sys.stderr)
        return 2
    if not text.strip():
        print("输入是空的。请把 App Review 发来的完整内容粘贴进来。" if zh else "The input is empty. Paste the full message from App Review.", file=sys.stderr)
        return 2
    print(explain_text(text[:200000], rules, zh, a.format, a.app, a.app_version))
    return 0


if __name__ == "__main__":
    sys.exit(main())
