# Metadata and screenshots

## Field limits (App Store Connect Help)
| Field | Limit | Notes | Source |
|---|---|---|---|
| Name | 2-30 characters | Unique; no keyword stuffing, prices or trademarks (2.3.7) | [App information](https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/) |
| Subtitle | 30 characters | No prices, no references to other apps, no unverifiable claims (2.3.7) | same |
| Promotional text | 170 characters | Can change without a new submission | [Platform version information](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/) |
| Description | 4000 characters | Plain text, no HTML | same |
| Keywords | **100 bytes** | Each keyword more than two characters; no other app or company names; name and company are already searchable. **Chinese: 3 bytes per character in UTF-8** - about 33 characters including commas | same |
| What's New | 4000 characters | Not available for the first version, required afterwards; describe significant changes specifically (2.3.12) | same |
| Support URL | full URL | Must lead to real contact information (1.5) | same |
| Privacy Policy URL | full URL | Required for iOS and macOS apps | App information |
| Copyright | "Year Owner" | Name of the person or entity that owns the rights, e.g. "2026 moastar". (Whether a brand name instead of the legal seller name is acceptable for an individual account needs verification.) | Platform version information |

Lint your metadata offline: copy `templates/metadata.example.json`, fill it, run
`python3 scripts/preflight.py --metadata metadata.json`.

## Content rules that cause rejections
- **2.3.1** All new features described specifically in Notes for Review; no misleading marketing.
- **2.3.3** Screenshots show the app in use - not only title art, login or splash screens.
- **2.3.7** No trademarks, popular app names, pricing or irrelevant phrases in metadata to game search. Words like "free", "限免", "打折" in the name/subtitle/keywords are risky.
- **2.3.8** Icons, screenshots and previews must be 4+ appropriate even if the app is rated higher.
- **2.3.10** No names, icons or imagery of other mobile platforms or marketplaces (Android, Google Play, 安卓/鸿蒙 stores) unless there is approved interactive functionality.
- **2.3.12** What's New must list significant changes.
- **5.2.1 / 5.2.5** Don't use others' trademarks; don't look like an Apple app (Finder, App Store...).

## Screenshots
Source: https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/
- 1 to 10 screenshots per device size, .jpeg/.jpg/.png.
- **Mac**: one of 1280x800, 1440x900, 2560x1600, 2880x1800 (16:10). Required for Mac apps.
- **iPhone**: at least one screenshot for "iPhone with Dynamic Island (medium display)". **iPad** (if supported): at least one for the 13-inch display. Check the page for the current pixel sizes; it changes with new devices.
- **No alpha channels or transparency.**
- App Store Connect can scale down from the largest required size if the UI is the same.

Lint: `python3 scripts/preflight.py --screenshots path/to/mac-shots --platform macos` (checks size, alpha, count).

## Making Mac screenshots that pass and sell
- Capture real windows of the shipping build on a clean user account (no personal files, no other apps' trademarks in view, no Lorem ipsum).
- Show the core job in the first two images. Captions are allowed as overlays (2.3.3).
- For menu bar apps, show the menu bar context so reviewers and users understand where the app lives.
- Localize captions for each storefront language you ship (zh-Hans for China mainland).

## App Review Information
- Contact details that are reachable during review.
- **Demo account** (and keep the backend on) if there is login (2.1). Or a built-in demo mode with Apple's prior approval.
- **Notes**: use `templates/review-notes.md` - how to reach every feature, why each sensitive entitlement/permission exists, anything that needs hardware, a short screen recording link if the flow is long.
