---
layout: page
title: "Mac App Store submission checklist: from archive to App Review"
description: "A step-by-step Mac App Store submission checklist: build settings, archive checks, upload, App Store Connect version page, App Review Information and what to do if rejected."
permalink: /mac-app-store-submission-checklist/
---

# Mac App Store submission checklist

A step-by-step path from build to submission, with the checker at the right moments. It is summarized from the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit) workflow reference.

## 0. One-time setup

- Apple Developer Program membership (individual or organization).
- Paid Apps agreement, tax and banking, if you charge.
- Bundle ID registered and the app record created. The bundle ID cannot change after you upload a build.
- EU Digital Services Act trader status declared before submitting a new app.

## 1. Build the right thing

- A separate App Store target or configuration if you also ship Developer ID.
- Info.plist: version (`CFBundleShortVersionString`), build number (`CFBundleVersion`, up for every upload), category, minimum OS, `ITSAppUsesNonExemptEncryption`, purpose strings for everything you access.
- Entitlements: sandbox on, nothing unused.
- `PrivacyInfo.xcprivacy` in the app and in each framework that needs one ([guide](privacy-manifest-itms-91053.md)).
- Check Apple's [upcoming requirements](https://developer.apple.com/support/upcoming-requirements/) for the current Xcode and SDK minimum.

## 2. Archive and inspect the archive

Product > Archive, then run the checker on the archive. It is the closest thing to what Apple receives:

```bash
python3 skills/appstore-review/scripts/preflight.py ~/Library/Developer/Xcode/Archives/<date>/MyApp.xcarchive
```

Fix every FAIL.

## 3. Upload

Organizer > Distribute App > App Store Connect. Wait for processing and answer export compliance if the encryption key is not set. An ITMS error here is an upload error, not a review rejection.

## 4. Fill in the version page

- Mac screenshots (16:10 sizes, no alpha), description, keywords (100 **bytes**), support URL, privacy policy URL, copyright, What's New.
- App Privacy label consistent with the manifest and your policy.
- Age rating questions, pricing and availability, in-app purchases attached to the version.

```bash
python3 skills/appstore-review/scripts/preflight.py --metadata metadata.json --screenshots shots/
```

## 5. App Review Information

Contact details, a demo account or demo mode, and Notes that explain sensitive entitlements and permissions and how to reach every feature (menu bar location, how to grant permissions).

## 6. Submit and watch

- If rejected: [how to reply](how-to-reply-to-app-review.md).
- Fixes for specific guidelines: [2.1](guideline-2-1.md), [4.3](guideline-4-3.md), [5.1.1](guideline-5-1-1-purpose-strings.md), [sandbox](mac-sandbox-hardened-runtime.md).

## Update releases: short list

- Build number increased.
- What's New describes the changes; new features described in Review Notes.
- New permissions have purpose strings and Review Notes.
- New SDKs have privacy manifests; privacy label updated.
- Checker run on the new archive.

{% include cta.md %}
