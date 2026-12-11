## App Store submission and review

When the task involves submitting or updating an app on the Mac App Store or iOS App Store, an App Review rejection, App Sandbox / entitlements, Info.plist purpose strings, PrivacyInfo.xcprivacy, signing or App Store metadata:

1. Read `<SKILL_DIR>/SKILL.md` and follow it. Load files under `<SKILL_DIR>/references/` only when needed.
2. Run `python3 <SKILL_DIR>/scripts/preflight.py <.app | .xcarchive | .ipa | project folder>` (add `--lang zh` for Chinese) before giving advice, and fix FAIL items first.
3. Cite Apple's documentation for every rule; mark anything unverified as "needs verification".
4. Never submit to App Store Connect or reply to App Review yourself; draft the text for the user.
