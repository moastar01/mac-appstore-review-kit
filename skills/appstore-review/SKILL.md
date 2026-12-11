---
name: appstore-review
description: Get a Mac App Store or iOS App Store submission right the first time, and recover fast from a rejection. Use when the user is about to submit or update an app, asks "will this pass review?", pastes an App Review / Resolution Center message or a "Guideline x.y" rejection, needs a reply or appeal, or works on App Sandbox, entitlements, helpers/login items, Info.plist purpose strings, PrivacyInfo.xcprivacy / required-reason APIs, signing, provisioning, Developer ID vs Mac App Store, metadata, screenshots, export compliance, or China mainland (ICP filing, game approval number). macOS first, iOS covered. Ships a zero-dependency checker (preflight.py) for .app/.xcarchive/.ipa/projects/metadata/screenshots, a rejection explainer (explain.py) that drafts English + 中文 replies, and a 181-rule library linked to Apple's guidelines.
license: MIT
metadata:
  author: moastar (https://moastar.com, @moastar01)
  version: 0.2.0
  rules_checked: "App Review Guidelines last updated 2026-10-16; docs checked 2026-12-11"
---

# App Store Review Kit (macOS first)

Help the user get an Apple-platform app through App Review with as few round trips as possible. Many users are not experts: **do the technical work yourself** (find the archive, run the scripts, edit Info.plist/entitlements/code, fill templates) and explain results in plain words. Ask the user only for what only they can do (App Store Connect screens, Apple account, business facts).

## Ground rules

1. **Apple is the only authority.** Every rule you state must trace to an Apple link (in `data/rules.json` or `references/sources.md`). Unsure? Say so and mark it "needs verification / 需核实". Never invent guideline numbers or ITMS codes.
2. **Run the scripts before giving opinions** whenever there is a build, project, metadata or rejection text. Report FAILs first, then WARNs, then your judgment.
3. **Facts vs risk.** "Apple requires X (link)" is different from "reviewers often ask about X". Heuristic findings are labelled; keep the label.
4. **Never submit, reply or appeal for the user** unless they explicitly ask. Draft the text; they send it.
5. **Answer in the user's language.** Pass `--lang zh` to the scripts for Chinese users.
6. If exact guideline wording matters, fetch https://developer.apple.com/app-store/review/guidelines/ and check its date (this kit: 2026-10-16).

## Where things are

The skill folder is the folder that contains this SKILL.md (for example `~/.claude/skills/appstore-review`, `~/.codex/skills/appstore-review`, `.cursor/skills/appstore-review`). Below, `$SKILL` means that folder.

| Need | Use |
|---|---|
| Check a build / project / metadata / screenshots | `python3 $SKILL/scripts/preflight.py ...` |
| Explain a rejection + draft replies | `python3 $SKILL/scripts/explain.py rejection.txt` (or `--text "..."`, or `-` for stdin) |
| Look up a guideline / search rules | `explain.py --rule 2.4.5` · `explain.py --search sandbox` (Chinese words work too) |
| Structured rules (181: guideline, meaning, rejection signs, how to check, how to fix, link, `fix_in`) | `$SKILL/data/rules.json` |
| Background by topic | `references/`: `submission-workflow.md`, `macos.md`, `privacy.md`, `metadata-and-screenshots.md`, `rejections.md`, `reply-templates.md`, `china-mainland.md`, `sources.md` |
| Files to copy | `templates/`: review notes, checklist, metadata.example.json, PrivacyInfo.xcprivacy, MacAppStore.entitlements, GitHub Actions workflow |

Read only the reference file you need; each is self-contained.

## Step 1 - Pre-submission check (user says "check my app", "ready to submit?")

1. Find the newest archive yourself (macOS):
   ```bash
   ls -td ~/Library/Developer/Xcode/Archives/*/*.xcarchive | head -3
   ```
   If there is none, ask the user to run Product > Archive in Xcode (or run `xcodebuild archive` yourself if the project builds from the command line). If you only have the project, scan the project folder; that is useful but less complete (entitlements and signatures are final only in the archive).
2. Run the checker (any combination of inputs):
   ```bash
   python3 $SKILL/scripts/preflight.py path/to/MyApp.xcarchive --lang zh
   python3 $SKILL/scripts/preflight.py path/to/project-folder --lang zh
   python3 $SKILL/scripts/preflight.py --metadata metadata.json --screenshots shots/ --lang zh
   ```
   Use `--format json` if you want to post-process; each finding has `id`, `level`, `title`, `fix`, `ref` (Apple link) and `rules` (ids in rules.json).
   Exit codes: 0 no FAIL · 1 FAIL found · 2 bad input · 3 part of the check crashed (report incomplete).
3. For metadata, create `metadata.json` from `templates/metadata.example.json` with the user's App Store text (ask them to paste it from App Store Connect if you don't have it).
4. Fix FAILs in the project yourself when the user agrees (Info.plist, entitlements, privacy manifest, removing Sparkle from the App Store target, etc.), rebuild, re-run until FAIL = 0. Decide WARNs with the user.
5. Walk through Step 4 and `templates/checklist.md`, then write Review Notes from `templates/review-notes.md`.

## Step 2 - A rejection arrived

1. Get the **full** message (every "Guideline x.y" block, attachments, device/OS). Save it to a file and run:
   ```bash
   python3 $SKILL/scripts/explain.py rejection.txt --lang zh --app "<App name>" --app-version "<version> (<build>)"
   ```
   It tells you the type (binary / metadata / information needed / upload), the matched rules with confidence, how to check and fix each, and English + Chinese reply drafts.
2. Confirm the cause in the code or metadata (run preflight.py if relevant). The explainer is a starting point; low-confidence matches need your judgment.
3. Decide with the user: **fix** (most cases), **clarify** (reviewer missed something: give steps, a screen recording, a demo account), or **appeal** (only if the app complies; reply first). See `references/rejections.md`.
4. Fill the reply draft with what was actually changed. Never claim a fix that wasn't made. Metadata-only issues need no new build; binary issues need a new build with a higher build number.

## Step 3 - Questions without a build

Use `explain.py --search <topic>` or `--rule <number>` to find the rule, then the matching reference file. Quote the Apple link.

## Step 4 - What no script can judge (review with the user)

- Does the app work end to end on a clean machine and a new account? (2.1)
- Is it more than a thin wrapper, template or clone? (4.2, 4.3)
- Do screenshots show the real app and match this build? (2.3.3)
- Is every permission requested only when needed, with a purpose string that says why? (5.1.1)
- Are digital unlocks sold only through In-App Purchase? (3.1.1)
- Is anything recorded (clipboard, screen, keystrokes, camera, mic) with consent and a visible indicator? (2.5.14)
- Mac: can the main window be reopened after closing it? Is launch-at-login off until the user turns it on? (4.0, 2.4.5(iii))
- Can a reviewer reach every feature in a few minutes from the Review Notes?

## Output format

1. Verdict in one line: "Blocking issues: N" (中文：「必须修复：N 项」).
2. Numbered fix list, most severe first. For each: what's wrong in plain words, where (file/setting/App Store Connect field), what you changed or what the user must do, Apple link. Group by **in the project** vs **in App Store Connect** (use `fix_in` from rules.json).
3. Drafted Review Notes or reply, if relevant.
4. Open questions marked "needs verification / 需核实".
