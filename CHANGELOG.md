# Changelog

## Unreleased — 2026-12-12 (documentation and search visibility)
- **README rewrite** in all six languages (English, 简体中文, 繁體中文, 日本語, 한국어, Español): keyword-rich title and intro, badges (CI, license, release, languages), who it is for, features, 30-second quick start, fresh real output of `preflight.py` and `explain.py` (including an ITMS-91053 sample), a table of 21 common rejections and upload errors taken from `data/rules.json`, expanded FAQ, roadmap and a short call to action. The language switcher is now real HTML links; before, GitHub showed it as plain text.
- **GitHub Pages site** in `docs/` (Jekyll, `jekyll-seo-tag`, `jekyll-sitemap`): guides for Guideline 2.1, 4.2, 4.3 and 5.1.1, privacy manifest and ITMS-91053, Mac sandbox and Hardened Runtime, notarization and Developer ID, replying to App Review, a submission checklist, the FAQ (with FAQPage structured data), the comparison page and a short Chinese page. `robots.txt` and a sitemap are included.
- `references/sources.md`: ITMS note updated (the docs name four well-known privacy upload codes).
- The maintainer-only note about uploading the social preview image was removed from the README.

## 0.3.0 — 2026-12-12
- **Repository address**: all install commands and the README animations now point to `moastar01/mac-appstore-review-kit` (no placeholders left). The animations were re-recorded; the terminal font is slightly smaller so the longer install line fits on one line.
- **README translations**: 日本語 (`README.ja.md`), 한국어 (`README.ko.md`), 繁體中文 (`README.zh-TW.md`) and Español (`README.es.md`). Every README starts with the same language switcher: English | 简体中文 | 繁體中文 | 日本語 | 한국어 | Español.
- `tests/check_links.py` now also checks relative links and images in every Markdown file, offline (`--offline` skips the network part).

## 0.2.1 — 2026-12-11
- **README animation** (English + Chinese GIF, MP4 fallback) in `assets/`, recorded from the real scripts with [vhs](https://github.com/charmbracelet/vhs); `assets/demo/record.sh` re-records both. GitHub cover image `assets/social-preview.png` (1280×640), drawn from `rules.json` by `assets/demo/make_social_preview.py`.
- `preflight.py --top N`: show only the N worst findings; the summary and exit code still count everything.
- Scripts now find `data/rules.json` when they are started through a symlink.
- 34 tests (6 new for `--top` and the assets).

## 0.2.0 — 2026-12-11
Second round, focused on "useful without being an expert".
- **Rule library** `data/rules.json`: 181 structured rules (105 guideline numbers + upload/App Store Connect issues), bilingual, each with meaning, rejection signs, how to check, how to fix, where to fix (`fix_in`) and an Apple link (numeric anchors verified against the guidelines page).
- **explain.py**: paste a rejection (file, `-` for stdin, or `--text`) and get the type (binary / metadata / information needed / upload), matched rules with confidence, fix steps, and English + Chinese Resolution Center drafts. Also `--rule` and `--search` (Chinese works).
- **Evaluation**: `tests/run_eval.py` scores preflight scenarios, rejection matching on a tuning set and a held-out set, rule integrity and robustness. `python3 -m unittest` runs everything (28 tests at the time; 34 in 0.2.1).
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
