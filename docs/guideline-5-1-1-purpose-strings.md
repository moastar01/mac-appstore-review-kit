---
layout: page
title: "Guideline 5.1.1 privacy rejection: purpose strings, privacy policy, account deletion"
description: "Fix App Store Guideline 5.1.1 privacy rejections: vague NS UsageDescription purpose strings, missing privacy policy link, unnecessary data requests and missing in-app account deletion. Includes ITMS-90683."
permalink: /guideline-5-1-1-purpose-strings/
---

# Guideline 5.1.1 privacy rejections

Guideline 5.1.1 covers data collection and storage. The five causes below make up most 5.1.1 rejections for indie apps. Apple's wording is on the [guidelines page](https://developer.apple.com/app-store/review/guidelines/#5.1.1). This summary is from the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit).

## 1. Vague or empty purpose strings (5.1.1(ii))

Every permission prompt shows the text you put in an `NS…UsageDescription` key of Info.plist. Write **what** you access, **which feature** uses it and the **benefit**:

- Good: "Lets you attach photos from your library to a note."
- Rejected: "Needs photo access."

Also: localize the strings for every language you ship, ask at the moment the feature is used rather than at launch, and give the user a way forward if they decline (5.1.1(iv)). Apple's list of keys is in [Protected resources](https://developer.apple.com/documentation/bundleresources/protected-resources).

**Mac note:** some keys exist only on macOS, and keys that people copy from iOS (for example `NSLocationWhenInUseUsageDescription`) are not documented for macOS, where location uses `NSLocationUsageDescription`.

## 2. Missing purpose string at upload (ITMS-90683)

If your app, or an SDK it links, references an API that needs a usage description and the key is missing, App Store Connect reports **ITMS-90683 Missing purpose string**. Add the key with a specific sentence, even if only an SDK references the API.

## 3. No privacy policy link (5.1.1(i))

You need a privacy policy URL in App Store Connect **and** an easy-to-find link inside the app. It should say what is collected, how, why, who gets it, retention and deletion, and how to revoke consent.

## 4. Requesting data you do not need (5.1.1(iii))

Map each permission and each collected field to a feature. Remove permissions and entitlements the shipping build does not use.

## 5. Account creation without deletion (5.1.1(v))

If users can create an account, they must be able to **start account deletion inside the app**. Do not force sign-in for features that do not need an account.

## Mac permissions at launch

Asking for Accessibility, Full Disk Access or Screen Recording immediately at launch, with no context, is a common cause of 5.1.1 and 2.5.14 questions. Ask when the feature is first used, explain why in the UI and describe how to grant the permission in Review Notes.

## Check it automatically

```bash
python3 skills/appstore-review/scripts/preflight.py MyApp.app    # empty / short / wrong-platform purpose strings, missing keys
python3 skills/appstore-review/scripts/explain.py --rule 5.1.1
```

Related: [privacy manifest and ITMS-91053](privacy-manifest-itms-91053.md).

{% include cta.md %}
