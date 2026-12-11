## App Store submission and review

When the task involves submitting or updating an app on the Mac App Store or iOS App Store, an App Review rejection, App Sandbox / entitlements, Info.plist purpose strings, PrivacyInfo.xcprivacy, signing or App Store metadata:

1. Read `<SKILL_DIR>/SKILL.md` and follow it. Load files under `<SKILL_DIR>/references/` only when needed.
2. Before giving advice on a build or project, run `python3 <SKILL_DIR>/scripts/preflight.py <.xcarchive | .app | .ipa | project folder>` (add `--lang zh` for Chinese) and fix FAIL items first.
3. For a rejection message, save it to a file and run `python3 <SKILL_DIR>/scripts/explain.py <file> --lang zh`; it maps the text to guidelines and drafts English + Chinese replies.
4. Look up rules with `explain.py --rule 2.4.5` or `--search <word>`; the full library is `<SKILL_DIR>/data/rules.json`.
5. Cite Apple's documentation for every rule; mark anything unverified as "needs verification".
6. Never submit to App Store Connect or reply to App Review yourself; draft the text for the user.
