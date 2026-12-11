#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_social_preview.py - draws assets/social-preview.png (1280x640, GitHub's size).

Numbers come straight from skills/appstore-review/data/rules.json, so the image
can never disagree with the repository. Needs Pillow (only for this script):

  pip install pillow && python3 assets/demo/make_social_preview.py
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.realpath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "social-preview.png")
S = 2  # draw at 2x, then shrink: smooth edges
W, H = 1280 * S, 640 * S

FONT_DIRS = ["/usr/share/fonts/truetype/sand-box/google", "/usr/share/fonts/truetype", "/usr/share/fonts/opentype", "/Library/Fonts", "/System/Library/Fonts", os.path.expanduser("~/Library/Fonts")]


def find(*names):
    for d in FONT_DIRS:
        for root, _, files in os.walk(d):
            for n in names:
                if n in files:
                    return os.path.join(root, n)
    return None


def font(names, size, index=0):
    p = find(*names)
    if not p:
        print("font not found: %s (install it or edit make_social_preview.py)" % names[0], file=sys.stderr)
        sys.exit(2)
    return ImageFont.truetype(p, size * S, index=index)


BOLD = ["FiraSans-Bold.ttf"]
MED = ["FiraSans-Medium.ttf"]
REG = ["FiraSans-Regular.ttf"]
MONO = ["FiraCode-VariableFont_wght.ttf"]
SYM = ["DejaVuSansMono-Bold.ttf", "DejaVuSans-Bold.ttf"]
CJK = ["NotoSansCJK-Bold.ttc"]

with open(os.path.join(ROOT, "skills", "appstore-review", "data", "rules.json"), encoding="utf-8") as f:
    rules = json.load(f)["rules"]
n_rules = len(rules)
n_guidelines = len({r["guideline"].split("-")[0].split("(")[0] for r in rules if r.get("guideline")})

BG1, BG2 = (17, 17, 27), (30, 30, 46)          # Catppuccin Mocha crust -> base
TXT, DIM, ACC = (205, 214, 244), (147, 153, 178), (203, 166, 247)
RED, GREEN, BLUE, PEACH = (243, 139, 168), (166, 227, 161), (137, 180, 250), (250, 179, 135)

base = Image.new("RGB", (W, H), BG1)
px = ImageDraw.Draw(base)
for y in range(H):  # vertical gradient
    t = y / H
    px.line([(0, y), (W, y)], fill=tuple(int(BG1[i] + (BG2[i] - BG1[i]) * t) for i in range(3)))
base = base.convert("RGBA")
# soft colour glows (additive)
add = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ad = ImageDraw.Draw(add)
ad.ellipse([W * 0.62, -H * 0.35, W * 1.15, H * 0.45], fill=(150, 100, 230, 70))
ad.ellipse([-W * 0.12, H * 0.72, W * 0.30, H * 1.3], fill=(80, 140, 230, 55))
add = add.filter(ImageFilter.GaussianBlur(120 * S))
img = Image.alpha_composite(base, add)
d = ImageDraw.Draw(img)


def text(xy, s, f, fill, anchor="ls"):
    d.text((xy[0] * S, xy[1] * S), s, font=f, fill=fill, anchor=anchor)


def rrect(box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([box[0] * S, box[1] * S, box[2] * S, box[3] * S], radius=r * S, fill=fill, outline=outline, width=width * S)


# --- left column --------------------------------------------------------
X = 72
rrect((X, 64, X + 262, 108), 22, fill=(49, 50, 68), outline=(88, 91, 112), width=1)
text((X + 22, 94), "OPEN SOURCE  ·  MIT", font(MED, 21), DIM)

text((X, 226), "App Store", font(BOLD, 96), TXT)
text((X, 318), "Review Kit", font(BOLD, 96), ACC)

sub = font(REG, 34)
text((X, 392), "macOS-first App Store review skill", sub, TXT)
text((X, 438), "+ preflight checker", sub, TXT)

# stats
sx, sy = X, 512
for num, label, col in ((str(n_rules), "rules", GREEN), (str(n_guidelines), "guideline numbers", BLUE), ("EN + 中文", "reports & reply drafts", PEACH)):
    fn = font(BOLD, 50) if num[0].isdigit() else font(CJK, 40)
    text((sx, sy + 8), num, fn, col)
    w = d.textlength(num, font=fn) / S
    text((sx, sy + 46), label, font(REG, 22), DIM)
    lw = d.textlength(label, font=font(REG, 22)) / S
    sx += int(max(w, lw)) + 46
text((X, 612), "Claude Code · Codex · Cursor      by moastar", font(MED, 22), DIM)

# --- terminal card on the right ------------------------------------------
cx0, cy0, cx1, cy1 = 664, 140, 1224, 500
rrect((cx0 + 8, cy0 + 14, cx1 + 8, cy1 + 14), 22, fill=(8, 8, 14))
rrect((cx0, cy0, cx1, cy1), 22, fill=(24, 24, 37), outline=(69, 71, 90), width=2)
for i, c in enumerate(((243, 139, 168), (249, 226, 175), (166, 227, 161))):
    d.ellipse([(cx0 + 26 + i * 30) * S, (cy0 + 24) * S, (cx0 + 44 + i * 30) * S, (cy0 + 42) * S], fill=c)
mono = font(MONO, 20)
sym = font(SYM, 20)
lines = [
    ("prompt", "python3 preflight.py BadMac.app"),
    ("fail", "Sparkle / custom updater detected"),
    ("fail", "App Sandbox is not enabled"),
    ("fail", "NSCameraUsageDescription is empty"),
    ("gap", ""),
    ("prompt", "python3 explain.py rejection.txt"),
    ("ok", "Guideline 2.4.5(vii): update mechanism"),
    ("ok", "Next: new build + reply draft (EN / 中文)"),
]
y = cy0 + 92
cjk_small = font(CJK, 18)
for kind, s in lines:
    if kind == "gap":
        y += 22
        continue
    x = cx0 + 30
    if kind == "prompt":
        text((x, y), "❯", sym, ACC)
        text((x + 32, y), s, mono, TXT)
    elif kind == "fail":
        text((x, y), "✗ FAIL", sym, RED)
        text((x + 96, y), s, mono, TXT)
    else:
        text((x, y), "✓", sym, GREEN)
        if "中文" in s:
            a, b = s.split("中文")
            text((x + 32, y), a, mono, TXT)
            wa = d.textlength(a, font=mono) / S
            text((x + 32 + wa, y + 1), "中文", cjk_small, TXT)
            text((x + 32 + wa + d.textlength("中文", font=cjk_small) / S, y), b, mono, TXT)
        else:
            text((x + 32, y), s, mono, TXT)
    y += 38

out = img.convert("RGB").resize((1280, 640), Image.LANCZOS)
out.save(OUT, optimize=True)
print("wrote", OUT, "-", n_rules, "rules,", n_guidelines, "guideline numbers")
