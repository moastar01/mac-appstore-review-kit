<p align="center"><b>English</b> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a></p>

# Mac App Store Review Kit: App Store rejection checker and a Claude Code / Codex / Cursor skill

<p align="center"><a href="https://github.com/moastar01/mac-appstore-review-kit/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/moastar01/mac-appstore-review-kit/tests.yml?branch=main&label=CI" alt="CI status"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/moastar01/mac-appstore-review-kit" alt="License: MIT"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/releases"><img src="https://img.shields.io/github/v/release/moastar01/mac-appstore-review-kit" alt="Latest release"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/README-EN%20%7C%20%E4%B8%AD%E6%96%87%20%7C%20%E6%97%A5%E6%9C%AC%E8%AA%9E%20%7C%20%ED%95%9C%EA%B5%AD%EC%96%B4%20%7C%20ES-blue" alt="README languages: English, Chinese, Japanese, Korean, Spanish"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Claude%20Code-skill-orange" alt="Claude Code skill"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Codex%20%7C%20Cursor-supported-lightgrey" alt="Codex and Cursor supported"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python 3.8+, no dependencies"></a></p>

**Avoid App Store rejections before you submit.** An open-source skill and preflight checker for AI coding tools that knows the App Review Guidelines (2.1, 4.3, 5.1.1, 2.4.5), Mac App Store sandbox and Hardened Runtime, notarization and Developer ID, privacy manifests and ITMS-91053. macOS first, iOS too.

<p align="center"><img src="assets/demo.gif" alt="Terminal recording: preflight.py flags a sample Mac app with red FAIL lines and fixes, then explain.py reads a rejection letter, names the guideline, says what to do next and drafts the reply" width="900"></p>
<p align="center"><sub>Real output of the scripts in this repo on synthetic samples, about 16 seconds. GIF not playing? <a href="assets/demo.mp4">Watch the MP4</a>. Re-record with <code>assets/demo/record.sh</code>.</sub></p>

**App Store Review Kit** is an open-source (MIT) skill for **Claude Code, Codex and Cursor**, plus two zero-dependency Python scripts, that checks your Mac or iOS app against the **App Review Guidelines** before you submit, and explains **App Store rejections** after. `preflight.py` inspects an `.xcarchive`, `.app`, `.ipa` or Xcode project (sandbox and entitlements, code signing, Hardened Runtime, Info.plist, privacy manifest and required-reason APIs, purpose strings, metadata, screenshots). `explain.py` turns a rejection email or an ITMS error into the matching guideline, a fix, and a reply draft for App Store Connect. It is **Mac App Store first** (Guideline 2.4.5 in depth), covers iOS, and ships a library of 181 rules in English and Chinese. Everything runs locally.

**Install in one line:** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`, then tell your AI tool *"check my app before I submit it"*.

MIT · by [moastar](https://moastar.com) ([@moastar01](https://x.com/moastar01)) · rules checked against the App Review Guidelines of **2026-10-16** · not affiliated with Apple, no approval guaranteed

Jump to: [Why this exists and who it is for](#why-this-exists-and-who-it-is-for) · [Features](#features) · [Quick start (30 seconds)](#quick-start-30-seconds) · [Real output](#real-output) · [Common App Store rejections it catches](#common-app-store-rejections-it-catches) · [How it is different from other App Store review skills](#how-it-is-different-from-other-app-store-review-skills) · [FAQ](#faq) · [Roadmap](#roadmap)

## Why this exists and who it is for

Many App Store rejections come from the same short list of causes: an unsandboxed helper, an unneeded entitlement, a Sparkle updater left in the Mac App Store build, a vague purpose string, a missing privacy manifest declaration, a reviewer who could not find a menu bar feature. Each one costs a review round trip of days. This kit makes your AI coding tool check for them first, and read the rejection correctly when one still arrives.

**It is for you if you:**

- are an indie developer or small team shipping to the **Mac App Store** (or iOS) and want fewer rejections;
- use **Claude Code, Codex or Cursor** and want the AI to apply real App Review rules instead of guessing;
- ship the same app through **Developer ID (notarized, outside the store) and the Mac App Store** and keep mixing up the two builds;
- just got a rejection email or an **ITMS-xxxxx upload error** and need to know what it means and what to reply;
- publish from **mainland China** (ICP number, Simplified Chinese metadata, account type): see `references/china-mainland.md`.

**It is not** a guarantee of approval, a replacement for reading Apple's guidelines, or a Google Play tool.

## Features

- **Preflight checker** (`preflight.py`) for `.xcarchive`, `.app`, `.ipa`, project folders, `Info.plist`, `.entitlements` and `PrivacyInfo.xcprivacy`. Reads signature and entitlements straight from the Mach-O binary, so it also runs on Linux and in CI. On a Mac it adds `codesign --verify` and the quarantine check.
- **Rejection explainer** (`explain.py`): paste Apple's message, get the guideline, how sure the match is, what to check, how to fix it, and a reply draft in English and Chinese. Understands ITMS codes.
- **181 structured rules**, 105 guideline numbers, 168 for macOS and 166 for iOS, each with meaning, rejection signs, how to check, how to fix and an Apple link (`data/rules.json`, English + 中文).
- **Mac App Store Guideline 2.4.5 in depth:** sandbox on the app *and every helper, login item, XPC service*, entitlements and temporary exceptions, launch at login, license keys, updaters, root helpers.
- **Privacy manifest validation:** the 5 required-reason API categories and 17 reason codes, SDK-only codes, tracking domains, APIs used but not declared, frameworks without a manifest.
- **Signing and distribution:** Developer ID vs Apple Distribution certificate, Hardened Runtime flag, provisioning profile type and expiry, notarization notes.
- **Metadata and screenshots:** field lengths (keywords counted in UTF-8 bytes), Mac screenshot sizes, alpha channel, mentions of other platforms.
- **Templates:** Review Notes, submission checklist, `PrivacyInfo.xcprivacy`, entitlements, a GitHub Actions workflow for your own app repo.
- **Works where you work:** Claude Code (`~/.claude/skills`), Codex (`~/.codex/skills` and an AGENTS.md snippet), Cursor (`.cursor/rules`), the shared `~/.agents/skills` folder, or plain Python in CI.
- **Private by design:** no upload, no account, no API key, Python 3.8+ standard library only.
- **README in 6 languages:** English, 简体中文, 繁體中文, 日本語, 한국어, Español.

## Quick start (30 seconds)

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents in one go
# or: ./install.sh claude | codex | agents | cursor /path/to/app-repo | ci /path/to/app-repo
```

Open your app project in your AI tool and say one of:

- "Check my app before I submit it to the Mac App Store."
- "I got this rejection, what do I do?" *(paste Apple's message)*
- "Write the Review Notes for this version."

The AI finds your newest archive, runs the checks, fixes what it can in your project, and tells you what to change in App Store Connect. Or run the scripts yourself:

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # only the 5 worst findings
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # explain the rejection text on your clipboard
python3 $S/explain.py --rule 2.4.5         # what does a guideline mean?
```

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

## Real output

Captured by running the scripts in this repository on the synthetic test app and a synthetic upload error from `tests/` (trimmed). The reports can also be printed in Chinese with `--lang zh`.

```text
$ python3 preflight.py BadMac.app --top 8
App Store preflight  BadMac.app  [macos]

✗ FAIL CFBundleIdentifier still contains an unresolved build variable: $(PRODUCT_BUNDLE_IDENTIFIER)
         → Built bundles must contain final values. Check the build setting that should expand it.
✗ FAIL CFBundleShortVersionString '1.0 beta' is not period-separated integers
         → Use a version such as 1.2.0 (digits and periods only).
         ↗ https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring
✗ FAIL CFBundleVersion 'build-7' is not one to three period-separated integers
         → Use a build number such as 42 or 1.0.42, and increase it for every upload.
         ↗ https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion
✗ FAIL No app icon reference found (CFBundleIconName / CFBundleIconFile)
         → Add an AppIcon set to the asset catalog and select it as the target's App Icon.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.1
✗ FAIL Sparkle / custom updater detected (Info.plist SUFeedURL/SUPublicEDKey) [2.4.5(vii)]
         → Mac App Store apps must update only through the Mac App Store (2.4.5(vii)). Exclude the updater from the App Store target.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5
✗ FAIL NSCameraUsageDescription is empty or a placeholder: '' [5.1.1]
         → Write a specific sentence: what you access and how the user benefits. Empty or generic purpose strings are a common 5.1.1 rejection.
         ↗ https://developer.apple.com/documentation/bundleresources/protected-resources
✗ FAIL Signing identity looks like: Developer ID Application
         → Developer ID is for distribution outside the Mac App Store (with notarization). Export via App Store Connect / Mac App Distribution instead.
✗ FAIL App Sandbox is not enabled (com.apple.security.app-sandbox) [2.4.5(i)]
         → Mac App Store apps must be sandboxed (Guideline 2.4.5(i)). Add the App Sandbox capability.
         ↗ https://developer.apple.com/documentation/security/app-sandbox
         … 31 more findings not shown (drop --top to see all)

Result: FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
Passing does not guarantee approval; App Review also judges what no script can see.
Understand a finding: python3 explain.py --rule <guideline, e.g. 2.4.5>
```

```text
$ cat upload-error.txt
ITMS-91053: Missing API declaration - Your app's code in the "Demo Notes" file references one or
more APIs that require reasons, including the following API categories:
NSPrivacyAccessedAPICategoryUserDefaults. While no action is required at this time, starting May 1,
2024, when you upload a new app or app update, you must include a NSPrivacyAccessedAPITypes array in
your app's privacy manifest to provide approved reasons for these APIs.

$ python3 explain.py upload-error.txt --app "Demo Notes" --app-version "1.2.0 (42)"
== Rejection explained ==
Type: upload issue
Next step: Upload/processing issue: fix the build or Info.plist and upload again; no reply to App Review is needed.
Mentioned keys/codes: ITMS-91053, NSPrivacyAccessedAPICategoryUserDefaults

1. [5.1.1] Missing API declaration in privacy manifest
   Confidence: medium (inferred from wording; matched: Missing API declaration, NSPrivacyAccessedAPIType, privacy manifest, NSPrivacyAccessedAPICategory)
   What it means: If your code or SDKs use required-reason APIs (file timestamps, system boot time, disk space, active keyboards, UserDefaults), declare each category with an approved reason in PrivacyInfo.xcprivacy. Apple's article names iOS, iPadOS, tvOS, visionOS and watchOS.
   How to check: Run preflight.py; it validates categories and reason codes and finds undeclared use.
   How to fix: Add PrivacyInfo.xcprivacy to the app target (template in templates/), pick reasons that match your use, update SDKs that ship their own manifests.
   preflight.py checks: pm_missing, pm_bad_cat, pm_bad_reason, pm_sdk_reason, pm_no_reasons, pm_undeclared, pm_framework
   ↗ https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api

(the output continues with reply drafts in English and Chinese)
```

```text
$ python3 explain.py --rule 4.3
1. [4.3(a)] Spam: multiple bundle IDs of the same app
   What it means: Don't submit several apps that are essentially the same (per city, per theme); combine them using IAP or settings.
   How to check: Compare with your other apps' features and binaries.
   How to fix: Merge into one app; explain differences if they're truly distinct.
   ↗ https://developer.apple.com/app-store/review/guidelines/#4.3

2. [4.3(b)] Spam: saturated category without unique value
   What it means: Apps indistinguishable from what's already widely available (flashlight, fortune, dating, wallpapers...) are rejected unless they offer a unique, high-quality experience.
   How to check: List what's unique compared to the top 5 apps in the category.
   How to fix: Add distinctive features and describe them clearly in the reply and Review Notes.
   ↗ https://developer.apple.com/app-store/review/guidelines/#4.3
```

## Common App Store rejections it catches

Guideline numbers and ITMS codes below come from the kit's rule library (`data/rules.json`). Details and Apple links: `python3 explain.py --rule <number>` or the [guides](https://moastar01.github.io/mac-appstore-review-kit/).

| Guideline / code | What it means | Auto check |
|---|---|:-:|
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | App crashed, froze or showed bugs during review (the classic 2.1 App Completeness rejection) | — |
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | The reviewer could not sign in: no demo account or demo mode | — |
| **[2.1(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | In-app purchases not found, not submitted with the version, or not working | — |
| **[2.4.5(i)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac app not sandboxed (including helpers and login items) or asks for entitlements it does not need | ✓ |
| **[2.4.5(iii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Launches at login or keeps running after quit without the user's consent | ✓ |
| **2.4.5(vi)** | License screen, serial numbers or custom copy protection in the Mac App Store build | ✓ |
| **[2.4.5(vii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Own update mechanism (Sparkle etc.) in the Mac App Store build | ✓ |
| **2.5.1** | Non-public API or private framework found in the binary | ✓ |
| **2.5.14** | Recording the screen, keystrokes or clipboard without consent and a visible indicator | ✓ |
| **3.1.1** | Digital features unlocked outside In-App Purchase | ✓ |
| **3.1.2(c)** | Subscription paywall missing price, period, renewal terms, Terms of Use or Privacy links | — |
| **[4.2](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)** | Minimum functionality: a web wrapper or too little native value | — |
| **[4.3(a) / 4.3(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)** | Spam: near-duplicate apps or bundle IDs, or a saturated category with nothing unique | — |
| **4.8** | Third-party login without an equivalent privacy-friendly option such as Sign in with Apple | ✓ |
| **5.1.1(i)** | Privacy policy link missing or broken, in the app or in App Store Connect | ✓ |
| **[5.1.1(ii)](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | Vague or empty purpose string (for example NSCameraUsageDescription) | ✓ |
| **5.1.1(v)** | Account creation without account deletion inside the app | ✓ |
| **5.2.5** | Icon or UI confusingly similar to an Apple app such as Finder | — |
| **[ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | Upload email: ITMS-91053 "Missing API declaration". Code uses a required-reason API (UserDefaults, file timestamps, boot time, disk space, keyboards) with no reason in PrivacyInfo.xcprivacy | ✓ |
| **[ITMS-91061](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | Upload email: ITMS-91061 "Missing privacy manifest". A listed third-party SDK ships without a privacy manifest | ✓ |
| **[ITMS-90683](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | Upload email: ITMS-90683 "Missing purpose string". An API that needs permission is referenced but Info.plist has no usage description | ✓ |

<sub>✓ = `preflight.py` checks it automatically; — = covered by `explain.py`, the references and the checklist. Whether your exact case passes is always App Review's decision.</sub>

## Guides (also on the website)

Short, practical pages written from the kit's references. They are also published at **[moastar01.github.io/mac-appstore-review-kit](https://moastar01.github.io/mac-appstore-review-kit/)**:

- [Guideline 2.1 App Completeness: how to fix the rejection](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)
- [Guideline 4.3 Spam: duplicate apps and saturated categories](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)
- [Guideline 4.2 Minimum Functionality](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)
- [Guideline 5.1.1 privacy and purpose strings](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)
- [Privacy manifest and ITMS-91053 Missing API declaration](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)
- [Mac App Store sandbox, entitlements and Hardened Runtime (Guideline 2.4.5)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)
- [Notarization, Developer ID vs Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)
- [How to reply to App Review and appeal a rejection](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)
- [Mac App Store submission checklist](https://moastar01.github.io/mac-appstore-review-kit/mac-app-store-submission-checklist/)
- [FAQ](https://moastar01.github.io/mac-appstore-review-kit/faq/)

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

## How it is different from other App Store review skills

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

### How do I fix a Guideline 2.1 App Completeness rejection?
Guideline 2.1 is the catch-all for "the reviewer could not use your app". Reproduce the problem on a clean Mac or account with the newest OS, symbolicate the crash log, remove placeholder content, give the reviewer a demo account or demo mode, keep your servers up during review, and make sure in-app purchase products are attached to the version (2.1(b)). Then raise the build number, reply in App Store Connect with what changed, and resubmit. `python3 explain.py rejection.txt` drafts the reply. Longer guide: [Guideline 2.1](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/).

### What is ITMS-91053 "Missing API declaration"?
It is an App Store Connect upload message: your code, or a third-party SDK, calls an API that Apple lists as a *required-reason API* (file timestamps, system boot time, disk space, active keyboards, UserDefaults) but the bundle's `PrivacyInfo.xcprivacy` has no approved reason for it. Add an `NSPrivacyAccessedAPITypes` entry with the category and a reason code (for example `CA92.1` for UserDefaults used only by your app), in the app and in each framework that needs one. `preflight.py` validates categories and reason codes and flags APIs you use but did not declare. Apple's article names iOS-family platforms; for macOS-only apps, check Apple's current wording. Guide: [privacy manifest and ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/).

### Why was my Mac app rejected for the sandbox (Guideline 2.4.5(i))?
Mac App Store apps must be sandboxed, and that includes every nested helper, login item and XPC service. Typical causes: a helper without `com.apple.security.app-sandbox`, entitlements the app does not use, `files.all`, a temporary exception, or `network.server` with no explanation. Remove what you do not need, switch to user-selected files plus security-scoped bookmarks, and explain the rest in Review Notes. Guide: [sandbox and Hardened Runtime](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/).

### Developer ID vs Mac App Store: which one do I need, and do I need notarization?
They are two distribution channels. **Mac App Store:** App Review, sandbox required, Apple Distribution / Mac App Distribution signing, updates only through the store, in-app purchase for digital unlocks; notarization is not needed. **Developer ID (your own website):** no App Review, sandbox optional, Hardened Runtime and notarization required, your own updater (for example Sparkle). Many apps ship both from one codebase with separate targets. Guide: [notarization, Developer ID vs Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/).

### How do I reply to App Review?
Reply in the Resolution Center in App Store Connect, be specific, answer exactly what was asked, and say what you changed and how to verify it. If the reviewer misunderstood, explain how to reach the feature and attach a short screen recording. Do not ask for expedited review in the reply; use Apple's Contact Us form. Appeals go to the App Review Board, one per app. The kit has templates R1 (fixed), R2 (clarification), R3 (information) and A1 (appeal) in English and Chinese. Guide: [how to reply to App Review](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/).

### What does Guideline 4.3 Spam mean, and how do I respond?
4.3 targets several near-identical apps (4.3(a)) and categories full of look-alike apps (4.3(b)). Merge duplicates into one app with in-app purchases or settings, and describe what is genuinely different in your reply and Review Notes. Guide: [Guideline 4.3](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/).

### Why was my app rejected under Guideline 5.1.1 (privacy)?
Common reasons: no privacy policy link in the app and in App Store Connect, a vague or empty purpose string, asking for data you do not need, and account creation without in-app account deletion. Write one specific sentence per permission and ask at the moment of use. Guide: [Guideline 5.1.1 purpose strings](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/).

### Is Sparkle allowed in the Mac App Store?
No. Guideline 2.4.5(vii) says Mac App Store apps are updated only through the Mac App Store. Keep Sparkle in your Developer ID build and exclude it from the App Store target; the checker flags the framework and the `SUFeedURL` key.

### Does it work with Claude Code, Codex and Cursor?
Yes. `./install.sh claude` installs it as a Claude Code skill, `codex` as a Codex skill with an AGENTS.md snippet, `cursor` adds a Cursor rule and skill to your app repo, `agents` uses the shared `~/.agents/skills` folder, and `all` does the first three user-level installs at once. The scripts are plain Python, so any other tool or your CI can run them too.

### Do I need to know Xcode internals?
No. Ask your AI tool; the skill tells it where to look and what to run.

### Is my code sent anywhere?
No. The scripts only read local files and print a report. No account, no API key, no network access.

### Does it run on Linux or Windows?
Yes, including GitHub Actions on Ubuntu. Signatures are parsed but not cryptographically verified there; run it on a Mac for `codesign --verify` and the quarantine check.

### Does passing mean approval?
No. App Review also judges design, business model and behavior. The kit removes the avoidable rejections.

### Where do the rules come from?
Apple's App Review Guidelines and developer documentation, paraphrased; every rule links to its source. Unverified points are marked "needs verification".

## Roadmap

Ideas, in no particular order and without dates. Pull requests and issues are welcome.

- Anonymized real-world rejection cases from other developers in [cases/](cases/README.md).
- Verify the remaining "needs verification" items listed in `references/sources.md` against Apple's current pages.
- Map more App Store Connect upload (ITMS) errors to rules and checks.
- More checks for visionOS, tvOS and watchOS.
- Example setups for fastlane and Xcode Cloud next to the GitHub Actions template.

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

## Shipping outside the App Store too?

For **Developer ID** builds (your website, Homebrew, Sparkle updates) use the sister project **[Mac Release Kit](https://github.com/moastar01/mac-release-kit)**: an offline checker and skill for codesign, Hardened Runtime, notarytool, stapler, Gatekeeper, DMG/zip, Sparkle appcast EdDSA and Homebrew casks, with an explainer for notarization errors. This kit stays focused on App Store submissions and App Review.

## Contributing

Rule changes need an Apple link. Real rejection stories go in [cases/](cases/README.md). See [CONTRIBUTING.md](CONTRIBUTING.md).

## If it helped

If this kit saved you a rejection or a round trip, a ⭐ on the repository helps other developers find it. Know someone stuck on a rejection email? Send them this page. Real, anonymized rejection stories and rule corrections are the most useful contribution: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT © moastar. "App Store", "Mac App Store" and "Xcode" are trademarks of Apple Inc.
