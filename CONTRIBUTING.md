# Contributing

Thanks for helping other developers ship.

## Rules
1. **Every rule needs an Apple source.** Link to developer.apple.com (guidelines, documentation, help, news). Do not invent guideline numbers. If you are not sure, write "needs verification" (中文：需核实) and say what to check.
2. **No private data.** No real Team IDs, bundle identifiers, certificates, profiles, emails, App Store Connect screenshots with account details, or reviewer names.
3. **No copied code.** Snippets must be generic and written for this project.
4. **Keep SKILL.md short.** Detail belongs in references/. Agents load it only when needed.

## Adding or improving a rule
- Edit `skills/appstore-review/data/rules.json`. Every rule needs `title`, `summary`, `check`, `fix` in English and Chinese, `signs` (phrases App Review uses), `url` and `fix_in`.
- Summaries are written in your own words; don't paste guideline text.
- If you change matching, add a synthetic message to `tests/eval/rejections.json` and run `python3 tests/run_eval.py`. Do not tune on `rejections_holdout.json`; add new held-out samples before changing the matcher.

## Adding a check to preflight.py
- Standard library only, Python 3.8+.
- Add the message to the M table in both English and Chinese, with a fix and an Apple link.
- Mark pattern-based findings as heuristic.
- Add a fixture in tests/make_fixtures.py and a test in tests/test_preflight.py. Run `python3 -m unittest` and `python3 tests/run_eval.py`.

## Sharing a rejection case
Use the template in [cases/README.md](cases/README.md). Remove names, IDs and anything that identifies the app if you prefer.

## When Apple updates the guidelines
Update the date in SKILL.md, README files and references/sources.md, then review references/rejections.md and the checks that cite changed sections.
