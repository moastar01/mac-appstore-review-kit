# How this kit compares

Checked on **2026-12-11** by reading each repository's README and file tree on GitHub. Star counts are approximate at that date. Projects change; if something here is out of date, please open an issue. "—" means we did not find it in the README or file tree; "?" means we did not check.

## Similar projects

| Project | Stars | What it is | Platforms | Own executable check | License |
|---|---|---|---|---|---|
| [mjmirza/app-store-compliance](https://github.com/mjmirza/app-store-compliance) | ~11.7k | Large playbook + pre-submission guard hook, installers for many AI tools | iOS + Google Play (macOS notarization covered in docs) | Bash guard that scans iOS/Android **projects** | OpenRoots ORA 2.3 (not MIT) |
| [RevylAI/greenlight](https://github.com/RevylAI/greenlight) | ~2.5k | Go CLI scanner (code, privacy manifests, IPA, ASC metadata); optional cloud "verify" tier needs an account | iOS + Google Play | Go binary | MIT |
| [truongduy2611/app-store-preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | ~1.4k | Markdown skill: full guideline index + 10 app-type checklists (one for macOS), uses the asc CLI for metadata | iOS / macOS | — | MIT |
| [rorkai/app-store-connect-cli-skills](https://github.com/rorkai/app-store-connect-cli-skills) | ~1.2k | Skills that drive the asc CLI (builds, TestFlight, metadata, signing, notarization) | Apple | via asc CLI | MIT |
| [safaiyeh/app-store-review-skill](https://github.com/safaiyeh/app-store-review-skill) | ~0.5k | Skill that walks code through every guideline section | Apple (Swift, RN, Expo) | — | MIT |
| [devsemih/appstore-review-skill](https://github.com/devsemih/appstore-review-skill) | ~0.1k | Claude Code plugin; audit + rejection command that drafts a Resolution Center reply; evals | iOS + Android | shell inspector for iOS builds | MIT |
| [dabodamjan/app-store-rejection-checker](https://github.com/dabodamjan/app-store-rejection-checker) | ~0.1k | Skill that fetches live guidelines and runs agent-driven static checks | iOS / iPadOS | — | MIT |
| [cruisediary/apple-app-review-skills](https://github.com/cruisediary/apple-app-review-skills) | ~20 | 31 skills + 5 agents built from real rejection cases, Swift example patterns | iOS (badge lists macOS) | — (install script only) | MIT |
| [RedHiwiK/apple-app-store-release](https://github.com/RedHiwiK/apple-app-store-release) | ~30 | Chinese end-to-end release skill (metadata incl. ICP number, privacy, IAP, upload via ASC API) | iOS (iPad/macOS "similar") | Python ASC/metadata scripts | MIT |

## Gaps we saw, and what this kit does about them

| Gap in the field | This kit |
|---|---|
| Mostly iOS (+ Android); Mac App Store rules such as 2.4.5 (sandbox, login items, updaters, license keys, root) appear at most as a checklist | **macOS first**: references/macos.md + checks for sandbox on app **and every nested helper/login item/XPC/extension**, updater, privileged helper, launch-at-login, license-key UI, Developer ID vs App Store signing, the 2025 quarantine-attribute rule |
| Checkers scan source projects or iOS IPAs; none we found inspects a built **macOS .app / .xcarchive** | preflight.py reads .app, .xcarchive, .ipa **and** Xcode projects |
| Built-app checks usually need macOS (codesign) | Parses the Mach-O code signature itself: embedded entitlements, ad-hoc flag, Hardened Runtime flag, certificate type, architectures, SDK version, provisioning profile type/expiry - works on Linux/Windows/CI too; adds codesign verification on a Mac |
| Privacy manifests checked for presence | Validates every category and reason code against Apple's table, flags SDK-only codes, and finds undeclared categories in source or binary strings |
| Metadata lint counts characters | Keywords counted in **UTF-8 bytes** (Chinese = 3 bytes), plus names, subtitles, URLs, price words, other platforms; screenshot size/alpha/count for Mac |
| Reply help is English-only where it exists | Reply, clarification, information, entitlement-justification and appeal templates in **English and Chinese**, aligned with Apple's own reply/appeal guidance |
| China mainland covered in one Chinese release skill, or not at all | references/china-mainland.md from Apple's pages: individual vs organization (seller name, no DBA), ICP filing match, game approval number and other permits, DSA trader status, banking/tax links |
| Rules sometimes lack sources | Every rule links to an Apple page; references/sources.md lists them with the check date; unverified points are labelled "needs verification" |

## What others do better (honest list)
- **mjmirza/app-store-compliance**: much larger pattern database, Google Play, hooks for many tools, a website.
- **greenlight**: fast compiled scanner, metadata pulled from App Store Connect, runtime verification of flows on devices.
- **devsemih**: evals with graders for measuring recall/false positives.
- **dabodamjan**: fetches the current guidelines at the start of every audit.
- **rorkai**: automates the App Store Connect side end to end.

If you ship to Google Play too, use one of them alongside this kit.
