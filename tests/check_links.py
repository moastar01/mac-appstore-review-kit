#!/usr/bin/env python3
"""Check links in the repository.

Relative links and images in every Markdown file (including all README translations)
are checked offline: the target file must exist. Apple / GitHub URLs are then checked
online (needs network); pass --offline to skip that part.

    python3 tests/check_links.py

developer.apple.com/documentation pages are rendered by JavaScript, so they are
checked through Apple's JSON data endpoint, which returns 404 for missing pages.
Other pages are fetched and their <title> is checked for "Page Not Found".
"""
import concurrent.futures
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"


def collect():
    urls = set()
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in files:
            if not f.endswith((".md", ".py", ".json", ".mdc", ".sh", ".yml")):
                continue
            text = open(os.path.join(d, f), encoding="utf-8", errors="replace").read()
            for u in re.findall(r"https?://[^\s\"'<>|\x60\u0080-\uffff]+", text):
                u = u.rstrip(".,;:*")
                while u.endswith(")") and u.count("(") < u.count(")"):
                    u = u[:-1]
                u = u.rstrip(".,;:*")
                if re.search(r"apple\.com|github\.com/[a-z]", u) and "DTDs" not in u and "tutorials/data" not in u:
                    urls.add(u)
    return sorted(urls)


def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            try:
                body = r.read(400000).decode("utf-8", "replace")
            except Exception:
                body = ""
            return r.status, body
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return "error: " + type(e).__name__, ""


def check(u):
    base = u.split("#")[0]
    if base.startswith("https://developer.apple.com/documentation/"):
        path = base[len("https://developer.apple.com/"):].rstrip("/").lower()
        code, _ = get("https://developer.apple.com/tutorials/data/" + path + ".json")
        return code, u
    code, body = get(base)
    m = re.search(r"<title>([^<]*)", body)
    if m and "not found" in m.group(1).lower():
        code = "soft 404"
    return code, u


def collect_relative():
    """(file, target) for every relative Markdown link or image whose target is missing."""
    missing = []
    count = 0
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in files:
            if not f.endswith(".md"):
                continue
            path = os.path.join(d, f)
            text = open(path, encoding="utf-8", errors="replace").read()
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            targets = re.findall(r"\]\(([^)\s]+)", text)
            targets += re.findall(r'(?:src|href)="([^"]+)"', text)
            for t in targets:
                if re.match(r"[a-z][a-z0-9+.-]*:", t, re.I) or t.startswith("#"):
                    continue
                count += 1
                rel = t.split("#")[0].split("?")[0]
                if not rel:
                    continue
                full = os.path.normpath(os.path.join(d, rel))
                if not os.path.exists(full):
                    missing.append((os.path.relpath(path, ROOT), t))
    return count, missing


def main():
    count, missing = collect_relative()
    print("%d relative links checked, %d missing" % (count, len(missing)))
    for f, t in missing:
        print("missing", t, "in", f)
    if "--offline" in sys.argv[1:]:
        return 1 if missing else 0
    urls = collect()
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        res = list(ex.map(check, urls))
    bad = [(c, u) for c, u in res if c != 200]
    print("%d links checked, %d problem(s)" % (len(urls), len(bad)))
    for c, u in bad:
        print(c, u)
    return 1 if (bad or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
