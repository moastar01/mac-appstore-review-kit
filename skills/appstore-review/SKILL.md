---
name: appstore-review
description: Get a Mac App Store or iOS App Store submission right the first time. Use when the user is preparing to submit or update an app on the App Store, asks "will this pass review?", hits an App Review rejection or Resolution Center message, needs to reply or appeal, or works on App Sandbox, entitlements, Info.plist purpose strings, PrivacyInfo.xcprivacy / required-reason APIs, signing, provisioning, notarization vs Mac App Store, metadata, screenshots, export compliance, or China mainland (ICP filing, game approval number) requirements. macOS first, iOS covered. Includes a zero-dependency checker script for .app, .xcarchive, .ipa, Xcode projects, metadata and screenshots, plus bilingual (English / 简体中文) reply templates.
license: MIT
metadata:
  author: moastar (https://moastar.com, @moastar01)
  version: 0.1.0
  rules_checked: "App Review Guidelines last updated 2026-10-16; docs checked 2026-12-11"
---

# App Store Review Kit (macOS first)

Help the user ship an Apple-platform app through App Review with as few round trips as possible. Be concrete, cite Apple, never promise approval.

## Ground rules

1. **Apple is the only authority.** Every rule you state must trace to an Apple page listed in `references/sources.md`. If you are not sure a rule exists, say so and mark it "needs verification / 需核实". Never invent guideline numbers or ITMS codes.
2. **Check the current guidelines when it matters.** This kit was checked against the guidelines dated 2026-10-16. If the user's question hinges on exact wording, fetch https://developer.apple.com/app-store/review/guidelines/ and check the date at the bottom.
3. **Run the checker before giving opinions** whenever there is a build, project or metadata to look at. Report its FAILs first, then WARNs, then your own judgment.
4. **Separate facts from risk.** "Apple requires X (link)" is different from "reviewers often ask about X". Label heuristics as heuristics.
5. **Never submit, reply, or appeal on the user's behalf** unless they explicitly ask; draft the text and let them send it.
6. **Answer in the user's language.** Chinese users get Chinese answers and the zh templates.

## Step 1 - Identify the situation

| User says / has | Go to |
|---|---|
| "Ready to submit?", a build, an archive, a project | Step 2 (run checker) then `references/submission-workflow.md` |
| A rejection message / Resolution Center / "Guideline X.Y" | Step 3 (rejection) |
| macOS specifics: sandbox, entitlements, helpers, login items, menu bar, accessibility, file access, Developer ID vs Mac App Store, notarization | `references/macos.md` |
| Privacy manifest, required-reason API, purpose strings, privacy labels | `references/privacy.md` |
| Name, subtitle, keywords, description, screenshots, What's New | `references/metadata-and-screenshots.md` |
| China mainland: ICP filing, individual vs organization account, games, Chinese metadata, banking/tax | `references/china-mainland.md` |
| Review Notes, reply, appeal, expedite | `references/reply-templates.md` |

Read only the reference file you need. Each one is self-contained.

## Step 2 - Run the checker

The script is `scripts/preflight.py` next to this file. Python 3.8+, standard library only.

```bash
# pick whatever the user has; any combination works
python3 <skill-dir>/scripts/preflight.py path/to/MyApp.app          # or .xcarchive / .ipa
python3 <skill-dir>/scripts/preflight.py path/to/project-folder      # folder containing the .xcodeproj
python3 <skill-dir>/scripts/preflight.py --metadata metadata.json --screenshots shots/
# options: --lang zh  --format md|json  --platform macos|ios  --strict
```

- Prefer the **built archive** (Product > Archive, then the .xcarchive in ~/Library/Developer/Xcode/Archives): entitlements and signatures are only final there.
- For metadata, copy `templates/metadata.example.json` and fill it from App Store Connect.
- On Linux/Windows, codesign and quarantine checks show SKIP; the script still parses the signature and entitlements from the binary.
- Exit code 1 means at least one FAIL.

Then: fix FAILs (each finding has a fix and an Apple link), decide on WARNs with the user, and explain anything the script cannot see (Step 4).

## Step 3 - Handle a rejection

1. Ask for the full rejection text (Guideline number + Apple's explanation + any screenshots). Do not guess from a summary.
2. Find the guideline in `references/rejections.md`: what it usually means, how to fix, whether to fix-and-resubmit or clarify.
3. Locate the cause in code/metadata (run the checker if relevant).
4. Decide with the user: **fix** (most cases), **clarify** (reviewer misunderstood; provide steps, video, demo account), or **appeal** (only if the app complies; reply first, then use the App Review Board form).
5. Draft the Resolution Center reply from `references/reply-templates.md` (zh and en). Keep it short, factual, numbered, one guideline per section, no emotion.
6. Remind: a metadata-only rejection can be fixed and resubmitted with the same build (per App Store Connect Help).

## Step 4 - What the script cannot judge (always review manually)

- Does the app work end to end on a clean machine with a new account? (2.1)
- Is it more than a thin wrapper / template / clone? (4.2, 4.3)
- Do screenshots show the app in use and match the binary? (2.3.3)
- Is every permission requested only when needed, with a purpose string that says why? (5.1.1)
- Are digital unlocks sold only through In-App Purchase? (3.1.1)
- Is anything recorded (clipboard, screen, keystrokes, camera, mic) with consent and a clear indicator? (2.5.14)
- Are Review Notes enough for a reviewer to reach every feature in a few minutes? Use `templates/review-notes.md`.
- For a full pre-submission pass (App Store Connect fields, agreements, pricing, export compliance, age rating), walk through `templates/checklist.md` with the user.

## Output format

Give the user: (1) a verdict line - "blocking issues: N"; (2) a numbered fix list, most severe first, each with file/setting and Apple link; (3) the drafted Review Notes or reply if relevant; (4) open questions marked "needs verification".
