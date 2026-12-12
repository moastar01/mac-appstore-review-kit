---
layout: page
title: "Notarization, Developer ID vs Mac App Store: which one do you need?"
description: "Developer ID vs Mac App Store: review, sandbox, Hardened Runtime, notarization, signing identity, updates and payments compared. When you need notarization and how to ship both from one codebase."
permalink: /notarization-developer-id-vs-mac-app-store/
---

# Notarization, Developer ID vs Mac App Store

A Mac app can reach users through the Mac App Store, through your own website with a Developer ID signature, or both. The two channels have different rules, and mixing up the builds is a common source of rejections. This is a summary from the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit).

| | Mac App Store | Developer ID (your website) |
|---|---|---|
| Review | App Review against the guidelines | No App Review; automated notarization |
| Sandbox | Required | Optional |
| Hardened Runtime | Not required | Required for notarization |
| Notarization | Not needed. Apple says the App Store submission process includes equivalent security checks | Required for software built after June 1, 2019 (macOS 10.15 and later) |
| Signing identity | Apple Distribution / Mac App Distribution, plus Mac Installer Distribution for the package | Developer ID Application (and Developer ID Installer for a pkg) |
| Updates | Only through the Mac App Store | Your own, for example Sparkle |
| Payments for digital features | In-App Purchase (3.1.1) | Anything |

Sources: Apple's [Notarizing macOS software before distribution](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution) and Guideline [2.4.5](https://developer.apple.com/app-store/review/guidelines/#2.4.5).

## Typical mix-ups

- Uploading a build signed with a **Developer ID** certificate to App Store Connect. Export through *Distribute App > App Store Connect* instead.
- Leaving **Sparkle** or a "Check for Updates" menu item in the App Store target (2.4.5(vii)).
- Leaving a **license-key screen** in the App Store build (2.4.5(vi)).
- Submitting a build with a **quarantine attribute** (com.apple.quarantine) inside the bundle. Remove it before signing (`xattr -dr com.apple.quarantine MyApp.app`).
- Using the retired **altool** for notarization. Use notarytool or Xcode 14 and later.

## Shipping both from one codebase

Use a separate target or build configuration for each channel, with its own entitlements, Info.plist and compile flags (for example an APP_STORE flag). The App Store build has no updater, no license-key UI, no privileged helper and the sandbox on. Run the checker on **both** archives.

## Releasing the Developer ID build

For the Developer ID side (signing inside-out, notarytool, stapling, DMG, Sparkle appcast and Homebrew cask), use the sister project [Mac Release Kit](https://github.com/moastar01/mac-release-kit). Its offline checker verifies the signature, Hardened Runtime, timestamp and stapled ticket of the .app, .dmg or .zip you ship, and its explainer turns notarytool and Gatekeeper errors into fix commands. Guides: [notarytool errors](https://moastar01.github.io/mac-release-kit/notarytool-errors/), ["app is damaged"](https://moastar01.github.io/mac-release-kit/app-is-damaged-and-cant-be-opened/).

## Check it automatically

```bash
python3 skills/appstore-review/scripts/preflight.py MyApp.xcarchive
```

It reports the certificate type (Developer ID, distribution or development), the Hardened Runtime flag and quarantine attributes, and runs `codesign --verify` when you use it on a Mac.

{% include cta.md %}
