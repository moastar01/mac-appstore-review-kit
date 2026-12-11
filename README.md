# App Store Review Kit — macOS first

**Get your Mac (and iOS) app through App Review the first time.** A skill for Claude Code, Codex and Cursor plus a zero-dependency checker that inspects your built app the way App Store Connect and App Review will.

[简体中文](README.zh-CN.md) · MIT · by [moastar](https://moastar.com) ([@moastar01](https://x.com/moastar01))

> Rules checked against the App Review Guidelines dated **2026-10-16** and Apple documentation on **2026-12-11**. Every rule links to its Apple source. Nothing here guarantees approval.

## Why this one

Most App Store skills are written for iPhone apps and stop at reading your source code. Mac developers hit different walls: the sandbox, helpers that aren't sandboxed, a forgotten Sparkle framework, a Developer ID signature on a store build, a quarantine attribute that blocks the upload. This kit is built around those.

- **macOS is first-class.** Guideline 2.4.5 end to end: sandbox on the app *and every helper, login item, XPC service and extension*, launch-at-login consent, updaters, license keys, privileged helpers, Developer ID vs Mac App Store, notarization, security-scoped bookmarks, menu bar apps, Accessibility / Screen Recording permissions.
- **Checks the real build, on any OS.** `preflight.py` reads a **.app, .xcarchive, .ipa or Xcode project**. It parses the Mach-O code signature itself — embedded entitlements, ad-hoc and Hardened Runtime flags, certificate type, architectures, SDK version, provisioning profile — so it works on Linux and CI too, and adds `codesign --verify` and quarantine checks on a Mac.
- **Privacy manifest validation, not just presence.** All five required-reason categories and their 17 reason codes from Apple's table; flags SDK-only codes and categories you use but didn't declare.
- **Metadata and screenshots offline.** Keywords counted in UTF-8 **bytes** (a Chinese character is 3), names, subtitles, URLs, price words, other platforms; Mac screenshot sizes, alpha and count.
- **When it's rejected:** a guideline-by-guideline playbook, and reply / clarification / appeal / entitlement-justification templates in **English and Chinese**, following Apple's own advice on replies and appeals.
- **China mainland section** from Apple's pages: individual vs organization accounts, ICP filing, game approval numbers and other permits, DSA trader status, tax and banking.
- **Small and honest.** SKILL.md is under 100 lines and loads detail files only when needed. Heuristics are labelled. Unverified points say "needs verification". Zero dependencies: Python 3.8+ standard library.

## Compared with similar projects

Checked 2026-12-11 from each project's README and file tree ([details and sources](docs/comparison.md)). ✓ = found, — = not found, ◐ = partial.

| | This kit | [app-store-compliance](https://github.com/mjmirza/app-store-compliance) | [greenlight](https://github.com/RevylAI/greenlight) | [preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | [appstore-review-skill](https://github.com/devsemih/appstore-review-skill) | [apple-app-review-skills](https://github.com/cruisediary/apple-app-review-skills) |
|---|---|---|---|---|---|---|
| Mac App Store (2.4.5) rules | ✓ in depth | ◐ docs | — | ◐ checklist | — | — |
| Own executable checker | ✓ Python, no deps | ✓ bash (projects) | ✓ Go | — | ◐ iOS build script | — |
| Inspects built **macOS .app / .xcarchive** | ✓ | — | — | — | — | — |
| Reads entitlements from the binary without macOS | ✓ | — | — | — | — | — |
| Required-reason code validation | ✓ | ? | ? | ◐ guidance | ? | ◐ guidance |
| Keyword **byte** limit / screenshot lint | ✓ | ? | ? | — | ? | — |
| Rejection reply templates | ✓ EN + 中文 | ? | — | ◐ review notes | ✓ EN | — |
| China mainland (ICP, permits, accounts) | ✓ | ◐ other stores | — | ◐ AI terms | — | — |
| Google Play | — | ✓ | ✓ | — | ✓ | — |
| License | MIT | ORA 2.3 | MIT | MIT | MIT | MIT |

If you also ship Android, pair this kit with one of the Google Play-capable tools.

## 30-second start

```bash
git clone https://github.com/OWNER/appstore-review-skill.git
cd appstore-review-skill

./install.sh claude            # Claude Code  -> ~/.claude/skills/appstore-review
./install.sh codex             # Codex        -> ~/.codex/skills/appstore-review (+ AGENTS.md snippet)
./install.sh cursor            # Cursor       -> run inside your app repo: .cursor/skills + .cursor/rules
./install.sh agents            # other Agent Skills tools -> ~/.agents/skills
```

Or just run the checker — no install needed:

```bash
python3 skills/appstore-review/scripts/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 skills/appstore-review/scripts/preflight.py path/to/MyApp            # project folder
python3 skills/appstore-review/scripts/preflight.py --metadata metadata.json --screenshots shots/ --lang zh
```

Options: `--platform macos|ios`, `--lang en|zh`, `--format text|md|json`, `--strict` (fail on warnings, for CI), `--no-source`.

### Sample output (excerpt, synthetic test app)

```text
✗ FAIL App Sandbox is not enabled (com.apple.security.app-sandbox) [2.4.5(i)]
         → Mac App Store apps must be sandboxed (Guideline 2.4.5(i)). Add the App Sandbox capability.
         ↗ https://developer.apple.com/documentation/security/app-sandbox
✗ FAIL Nested executable Library/LoginItems/BadHelper.app is not sandboxed [2.4.5(i)]
✗ FAIL Signing identity looks like: Developer ID Application
         → Developer ID is for distribution outside the Mac App Store (with notarization). Export via App Store Connect / Mac App Distribution instead.
✗ FAIL Reason E174.1 is not valid for NSPrivacyAccessedAPICategoryUserDefaults
         → Valid codes: 1C8F.1, AC6B.1, C56D.1, CA92.1.
✗ FAIL Sparkle / custom updater detected (Frameworks/Sparkle.framework) [2.4.5(vii)]
! WARN Entitlement com.apple.security.network.server needs a clear justification
! WARN DiskSpace appears to be used (BadMac: _statfs) but is not declared in the privacy manifest (heuristic)
- SKIP codesign not available; the signature was parsed but not cryptographically verified

Result: FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
```

## Example conversations

> **You:** I'm about to submit my menu bar app to the Mac App Store. Can you check it?
> **Agent:** *(archives, runs preflight.py on the .xcarchive)* 3 blocking issues: the login-item helper isn't sandboxed, Sparkle is still embedded, and the main purpose string for Desktop access is empty. Here is the fix for each, plus Review Notes that tell the reviewer where the menu bar icon is and why you need `network.server`.

> **You:** Rejected under 2.4.5(i): "The app uses entitlements that are not needed." What do I do?
> **Agent:** Lists your entitlements from the archive, maps each to a feature, removes two unused ones, and drafts an R1 reply with an entitlement-justification table — in English and Chinese.

> **You:** 我是个人开发者，第一次在中国大陆上架 Mac 应用，要注意什么？
> **Agent:** 按 china-mainland.md 说明个人/组织账号的卖家名、ICP 备案号与简体中文元数据一致、关键词 100 字节、DSA 交易者身份，以及哪些地方需要你自己再核实。

## What's inside

```text
skills/appstore-review/
  SKILL.md                      entry point: when to use, 4-step workflow, output format
  scripts/preflight.py          the checker (single file, stdlib only)
  references/
    submission-workflow.md      first release and update, step by step
    macos.md                    2.4.5, sandbox, entitlements, bookmarks, helpers, MAS vs Developer ID
    privacy.md                  purpose strings, privacy manifest, required-reason codes, labels, accounts
    metadata-and-screenshots.md field limits, content rules, screenshot specs
    rejections.md               guideline -> meaning -> fix -> reply
    reply-templates.md          EN/中文 replies, entitlement table, appeal
    china-mainland.md           中国大陆：账号、ICP、许可证、DSA、税务银行
    sources.md                  every Apple link used, with check date
  templates/                    review notes, checklist, metadata.json, PrivacyInfo.xcprivacy, entitlements
integrations/                   Cursor rule, Codex AGENTS.md snippet
tests/                          synthetic fixtures + 16 regression tests
cases/                          anonymized real-world cases (contributions welcome)
docs/comparison.md              competitor notes with sources
```

## What the checker covers

| Area | Checks |
|---|---|
| Info.plist | required keys, unresolved $(VARS) in built apps, version/build formats, category (macOS), minimum OS, icon, encryption key, Sparkle keys |
| Purpose strings | empty/placeholder/too short, wrong platform, missing for enabled entitlements or used APIs |
| Entitlements | sandbox (app + nested code), get-task-allow, temporary exceptions, files.all, network.server, Hardened Runtime exceptions, app-group format |
| Signature | signed / ad-hoc, certificate type (Developer ID vs distribution vs development), Hardened Runtime flag, codesign verify on macOS |
| Binary | architectures, platform/SDK/minimum OS, SDK minimum for iOS-family uploads, updater / privilege-escalation symbols |
| Profile | App Store vs development/ad hoc vs Developer ID, expiry, get-task-allow |
| Privacy manifest | structure, categories, reason codes, SDK-only codes, tracking domains, undeclared categories, frameworks without manifests |
| Source heuristics | private frameworks, hard-coded user paths, review-detection flags (2.5.19), license-key UI, login items, Accessibility/Screen capture APIs, third-party payment SDKs, account deletion, social login without an equivalent option, Lorem ipsum, other platforms |
| Upload hygiene | com.apple.quarantine attribute (macOS), icon 1024 px, icns ic10 |
| Metadata | lengths (keywords in bytes), missing fields, URLs, HTML, price words, other platforms, AI brand names for China mainland |
| Screenshots | Mac sizes, alpha, 1-10 per set |

Limitations: heuristics can be wrong; it cannot run your app, judge design or business-model questions, or see App Store Connect settings. On non-macOS systems the signature is parsed, not cryptographically verified.

## Tests

```bash
python3 tests/test_preflight.py      # builds synthetic apps/projects in a temp folder, 16 tests
python3 tests/make_fixtures.py /tmp/fixtures   # keep the fixtures to try the checker by hand
```

The fixtures are generated from scratch (tiny Mach-O files with hand-built signature blobs, fake profiles). No real app, certificate or account data.

## Contributing

Rule changes need an Apple link. Real rejection stories go in [cases/](cases/README.md). See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT © moastar. Not affiliated with Apple. "App Store", "Mac App Store" and "Xcode" are trademarks of Apple Inc.
