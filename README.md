<p align="center">**English** | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)</p>

# App Store Review Kit (macOS first)

<p align="center"><img src="assets/demo.gif" alt="Terminal recording: preflight.py flags a sample Mac app with red FAIL lines and fixes, then explain.py reads a rejection letter, names the guideline, says what to do next and drafts the reply" width="900"></p>
<p align="center"><sub>Real output of the scripts in this repo on synthetic samples, about 16 seconds. GIF not playing? <a href="assets/demo.mp4">Watch the MP4</a>. Re-record with <code>assets/demo/record.sh</code>.</sub></p>

**What it is:** a skill for Claude Code, Codex and Cursor, plus two small scripts, that checks your Mac or iOS app the way App Review will, before you submit.
**What it does for you:** finds what gets apps rejected (sandbox, entitlements, signing, privacy, metadata), explains any rejection email in plain words, and writes the reply for you in English and Chinese.
**Install in one line:** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`, then tell your AI tool *"check my app before I submit it"*.

[简体中文](README.zh-CN.md) · MIT · by [moastar](https://moastar.com) ([@moastar01](https://x.com/moastar01)) · rules checked against the App Review Guidelines of **2026-10-16** · not affiliated with Apple, no approval guaranteed

## How it works

```mermaid
flowchart LR
    A[Your app<br/>.xcarchive / .app / project] --> B[preflight.py<br/>checks the build]
    M[App Store text<br/>and screenshots] --> B
    B --> C{FAIL?}
    C -- yes --> D[AI fixes it with you<br/>each finding has a fix and an Apple link]
    D --> B
    C -- no --> E[Submit with Review Notes<br/>templates/review-notes.md]
    E --> F{App Review}
    F -- approved --> G[Shipped]
    F -- rejected --> H[explain.py<br/>reads the rejection]
    H --> I[Matched guideline, fix steps,<br/>reply draft EN + 中文]
    I --> D
```

Everything runs on your computer. Nothing is uploaded. No account, no API key, no dependencies beyond Python 3.8+ (already on macOS with Xcode).

## Quick start

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents in one go
# or: ./install.sh claude | codex | agents | cursor /path/to/app-repo | ci /path/to/app-repo
```

Then open your app project in your AI tool and say one of:

- "Check my app before I submit it to the Mac App Store."
- "I got this rejection, what do I do?" *(paste Apple's message)*
- "Write the Review Notes for this version."

The AI finds your newest archive, runs the checks, fixes what it can in your project, and tells you what to change in App Store Connect.

You can also run the scripts yourself:

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # only the 5 worst findings
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # explain the rejection text on your clipboard
python3 $S/explain.py --rule 2.4.5         # what does a guideline mean?
```

## Real output

From the synthetic test app in `tests/` (trimmed):

```text
$ python3 preflight.py BadMac.app
App Store preflight  BadMac.app  [macos]

✗ FAIL CFBundleIdentifier still contains an unresolved build variable: $(PRODUCT_BUNDLE_IDENTIFIER)
         → Built bundles must contain final values. Check the build setting that should expand it.
✗ FAIL Sparkle / custom updater detected (Info.plist SUFeedURL/SUPublicEDKey) [2.4.5(vii)]
         → Mac App Store apps must update only through the Mac App Store (2.4.5(vii)). Exclude the updater from the App Store target.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5
✗ FAIL Signing identity looks like: Developer ID Application
         → Developer ID is for distribution outside the Mac App Store (with notarization). Export via App Store Connect / Mac App Distribution instead.
✗ FAIL App Sandbox is not enabled (com.apple.security.app-sandbox) [2.4.5(i)]
         → Mac App Store apps must be sandboxed (Guideline 2.4.5(i)). Add the App Sandbox capability.
         ↗ https://developer.apple.com/documentation/security/app-sandbox
✗ FAIL Nested executable Library/LoginItems/BadHelper.app is not sandboxed [2.4.5(i)]
✗ FAIL Reason E174.1 is not valid for NSPrivacyAccessedAPICategoryUserDefaults
         → Valid codes: 1C8F.1, AC6B.1, C56D.1, CA92.1.
...
Result: FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
```

```text
$ python3 explain.py rejection.txt --app "Demo Notes" --app-version "1.2.0 (42)"
== Rejection explained ==
Type: binary rejection
Next step: Binary rejection: fix the app, upload a NEW build with a higher build number, reply in App Store Connect, then resubmit.

1. [2.4.5(vii)] Own update mechanism (Sparkle etc.)
   Confidence: high (message names Guideline 2.4.5(vii); matched: update, Sparkle, check for updates, update mechanism)
   What it means: Mac App Store apps must be updated only through the Mac App Store; Sparkle or any custom updater, update prompts or download links are not allowed.
   How to check: Look for Sparkle.framework, SUFeedURL, 'Check for Updates' menu items or download links.
   How to fix: Exclude the updater from the App Store target (separate target or build flag) and remove the menu item and Info.plist keys.
   ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5

== Reply draft (English) ==
Hello App Review Team,

Thank you for reviewing Demo Notes. We have addressed the issues in 1.2.0 (42):

Guideline 2.4.5(vii) - Own update mechanism (Sparkle etc.)
- Change: <what you changed and where - write what you actually did>
- How to verify: <steps: open X > click Y>
...
== Reply draft (Chinese) ==
...
```

## Why this one

| | This kit | [app-store-compliance](https://github.com/mjmirza/app-store-compliance) | [greenlight](https://github.com/RevylAI/greenlight) | [preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | [appstore-review-skill](https://github.com/devsemih/appstore-review-skill) |
|---|---|---|---|---|---|
| Rule library | **181 structured rules**, 105 guideline numbers, each with meaning, rejection signs, how to check, how to fix, Apple link, EN + 中文 (JSON) | 127 rejection patterns + JSON detection recipes | 24 code-scan rules | index of 100+ guidelines + 10 checklists | rule docs |
| Mac App Store 2.4.5 in depth (sandbox incl. helpers, login items, updaters, license keys, root) | ✓ | ◐ | — | ◐ checklist | — |
| Checks a built **macOS .app / .xcarchive** | ✓ | — | — | — | — |
| Reads entitlements and signature from the binary, works on Linux/CI | ✓ | — | — | — | — |
| Paste a rejection → guideline + fix + reply | ✓ script, EN + 中文 | appeal playbook | — | — | ✓ AI command, EN |
| Privacy-manifest reason-code validation | ✓ | ? | ? | guidance | ? |
| Keyword **byte** limit, Mac screenshot sizes | ✓ | ? | ? | — | ? |
| China mainland (accounts, ICP, permits) | ✓ | ◐ | — | ◐ | — |
| Evaluation suite with a held-out set | ✓ | ? | ? | — | ✓ evals |
| CI template for your app repo | ✓ | ✓ hooks | ✓ | — | — |
| Google Play | — | ✓ | ✓ | — | ✓ |
| License | MIT | ORA 2.3 | MIT | MIT | MIT |

Checked on 2026-12-11 from each project's README and file tree; "?" = not checked, "—" = not found. Details and what the others do better: [docs/comparison.md](docs/comparison.md). If you also ship Android, use one of the Google Play tools alongside this kit.

## Example conversations

> **You:** I'm about to submit my menu bar app to the Mac App Store. Can you check it?
> **AI:** *(finds the newest .xcarchive, runs preflight.py)* 3 blocking issues: the login-item helper isn't sandboxed, Sparkle is still embedded, and the Desktop folder purpose string is empty. I've fixed the entitlements and the Info.plist in the project; you still need to remove Sparkle from the App Store target (I've prepared the change, want me to apply it?). Here are Review Notes that tell the reviewer where the menu bar icon is.

> **You:** *(pastes)* "Guideline 2.4.5(i) - Your app incorporates entitlements that are not needed..."
> **AI:** *(runs explain.py)* This is about two entitlements: `files.all` and a temporary exception. Nothing in your code needs `files.all`, so I removed it. The exception is used by the export feature, so I switched it to a save panel plus a security-scoped bookmark. New build needed. Reply draft below, in English to send and in Chinese for you to check.

> **You:** 我是个人开发者，第一次在中国大陆上架 Mac 应用，要注意什么？
> **AI:** 个人账号在商店显示你的法定姓名；想显示品牌名得用法人实体注册组织账号。ICP 备案号要和简体中文元数据一致，关键词 100 字节（约 33 个汉字）……需要你自己确认的地方我标了「需核实」。

## What it checks

| Area | Checks |
|---|---|
| Info.plist | required keys, unresolved $(VARS), wrong value types, version/build format, category, minimum OS, icon, encryption key, Sparkle keys |
| Purpose strings | empty / placeholder / too short, wrong platform, missing for enabled entitlements or used APIs |
| Entitlements | sandbox on the app **and every nested helper / login item / XPC / extension**, get-task-allow, temporary exceptions, files.all, network.server, Hardened Runtime exceptions, app-group format |
| Signature & profile | unsigned / ad-hoc, certificate type (Developer ID vs distribution vs development), Hardened Runtime flag, profile type and expiry, codesign verify on macOS |
| Binary | architectures, SDK and minimum OS, upload SDK minimum for iOS-family, updater / privilege-escalation symbols, damaged executables |
| Privacy manifest | structure, all 5 categories and 17 reason codes, SDK-only codes, tracking domains, undeclared use, frameworks without manifests |
| Source heuristics | private frameworks, hard-coded user paths, review-detection flags (2.5.19), license-key UI, login items, Accessibility / screen capture, third-party payments, account deletion, social login without an equivalent option, Lorem ipsum, other platforms |
| Upload hygiene | com.apple.quarantine attribute (macOS), 1024 px icon, icns |
| Metadata | lengths (keywords in UTF-8 bytes), missing fields, URLs, HTML, price words, other platforms, AI brand names for China mainland |
| Screenshots | Mac sizes, alpha channel, 1-10 per set |

Limits: heuristics can be wrong; it cannot run your app, judge design or business-model questions, or see App Store Connect settings. On Linux/Windows the signature is parsed, not cryptographically verified (run on a Mac for that).

## Run it on every commit (GitHub Actions)

```bash
./install.sh ci /path/to/your-app-repo     # copies the checker + .github/workflows/appstore-preflight.yml
```

Commit and push. Each push gets a report in the job summary and fails if there is a FAIL. No secrets or certificates needed. Settings (project folder, metadata file, language, strict mode) are at the top of the workflow file.

## Tests and evaluation

```bash
python3 -m unittest            # 34 tests
python3 tests/run_eval.py      # scores the whole kit
```

```text
appstore-review evaluation
--------------------------------------------------------
preflight scenarios                  9 / 9    100.0%
rejection matching (tuning set)     38 / 38   100.0%
rejection matching (held-out set)   12 / 12   100.0%
robustness (odd inputs, no crash)   18 / 18   100.0%
rule library                       181 rules, 105 guideline numbers, 168 macOS / 166 iOS, 47 linked to preflight checks
rule library integrity             OK
```

The rejection messages are synthetic, written for this project in App Review's style; they are not real cases. The held-out set was written after tuning: its first run scored 11/12 (91.7%), the miss was fixed, so treat the 100% as optimistic. Fixtures are generated from scratch (tiny Mach-O files, fake profiles); no real app, certificate or account data. `python3 tests/check_links.py` checks every Apple link (needs network).

## FAQ

- **Do I need to know Xcode internals?** No. Ask your AI tool; the skill tells it where to look and what to run.
- **Is my code sent anywhere?** No. The scripts only read local files and print a report.
- **Does passing mean approval?** No. App Review also judges design, business model and behavior. The kit removes the avoidable rejections.
- **Where do the rules come from?** Apple's App Review Guidelines and developer documentation, paraphrased; every rule links to its source. Unverified points are marked "needs verification".

## What's inside

```text
skills/appstore-review/
  SKILL.md            entry point for the AI: when to use, steps, output format
  scripts/            preflight.py (checker), explain.py (rejections, rule lookup, reply drafts)
  data/rules.json     181 rules, bilingual, machine-readable
  references/         macOS, privacy, metadata & screenshots, workflow, rejections, replies, China mainland, sources
  templates/          review notes, checklist, metadata.json, PrivacyInfo.xcprivacy, entitlements, GitHub Actions
integrations/         Cursor rule, Codex AGENTS.md snippet
assets/               animation (GIF/MP4, EN + 中文), GitHub cover image; assets/demo/ re-records them
tests/                unit tests, evaluation suite, synthetic fixtures, link checker
cases/                anonymized real-world cases (contributions welcome)
docs/comparison.md    competitor notes with sources
```

## Contributing

**Maintainers:** to show the cover image when the repo is shared, open the repository on GitHub → *Settings* → *General* → *Social preview* → *Edit* → *Upload an image…* and pick `assets/social-preview.png` (1280×640).

Rule changes need an Apple link. Real rejection stories go in [cases/](cases/README.md). See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT © moastar. "App Store", "Mac App Store" and "Xcode" are trademarks of Apple Inc.
