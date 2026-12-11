# Changelog

## 0.2.0 — 2026-12-11
Second round, focused on "useful without being an expert".
- **Rule library** `data/rules.json`: 181 structured rules (105 guideline numbers + upload/App Store Connect issues), bilingual, each with meaning, rejection signs, how to check, how to fix, where to fix (`fix_in`) and an Apple link (numeric anchors verified against the guidelines page).
- **explain.py**: paste a rejection (file, `-` for stdin, or `--text`) and get the type (binary / metadata / information needed / upload), matched rules with confidence, fix steps, and English + Chinese Resolution Center drafts. Also `--rule` and `--search` (Chinese works).
- **Evaluation**: `tests/run_eval.py` scores preflight scenarios, rejection matching on a tuning set and a held-out set, rule integrity and robustness. `python3 -m unittest` runs everything (28 tests).
- **Robustness**: preflight.py never crashes on odd input (wrong plist types, damaged executables, non-zip .ipa, broken JSON, wrong privacy-manifest structure); friendly messages; exit codes 0/1/2/3 documented in `--help` with examples. JSON findings now include related rule ids.
- **CI**: GitHub Actions template for app repos (`./install.sh ci <repo>`) and a test workflow for this repo.
- **Installer**: `./install.sh all`; cursor target accepts a repo path.
- **Verified** (previously "needs verification"): App Sandbox information for temporary exceptions in App Store Connect; enrollment rules for individuals / sole proprietors vs organizations; app transfer basics; app-scope bookmark entitlement status; IPv6 support page.
- **Docs**: README rewritten (3-line intro, flowchart, real output); Chinese README written for Chinese readers; SKILL.md tells the AI to do the technical work itself.
- Link check: every Apple link verified; one broken link replaced.


## 0.1.0 — 2026-12-11
First release.
- SKILL.md with a 4-step workflow (route, check, handle rejection, manual review) and progressive references.
- preflight.py: .app / .xcarchive / .ipa / project / plist / entitlements / privacy-manifest inputs; metadata and screenshot lint; text, Markdown and JSON output; English and Chinese.
- References: macOS (2.4.5), privacy, metadata and screenshots, submission workflow, rejections, reply templates (EN/中文), China mainland, sources.
- Templates: review notes, checklist, metadata.json, PrivacyInfo.xcprivacy, Mac App Store entitlements.
- Installer for Claude Code, Codex, Cursor and Agent Skills folders.
- Rules checked against App Review Guidelines dated 2026-10-16.
