---
layout: page
title: "Guideline 2.1 App Completeness rejection: how to fix it"
description: "Fix an App Store Guideline 2.1 App Completeness or Information Needed rejection: crashes, demo account, placeholder content, in-app purchases not found. A step-by-step checklist and reply template."
permalink: /guideline-2-1/
---

# Guideline 2.1 App Completeness: how to fix the rejection

Guideline 2.1 is the catch-all for "the reviewer could not properly use your app". It shows up in four common forms. This page is a practical summary written for the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit); the guideline text itself is on [Apple's page](https://developer.apple.com/app-store/review/guidelines/#2.1).

## 1. The app crashed or had bugs (2.1(a))

- Read the crash logs attached to the message. Note the OS version and device type Apple names.
- Reproduce on a **clean user account**, with the archived **Release** build, without your development environment, on the newest OS.
- Symbolicate the crash, fix it, raise the build number, upload a new build and reply with what changed.

## 2. The reviewer could not sign in (2.1(a), demo account)

- If any feature needs sign-in, enter a working demo account in *App Review Information*, or offer a complete demo mode.
- Test it from a fresh install: check two-factor prompts, region locks, expiry and that your servers are up during review.
- Reply that the account is updated; usually no new build is needed.

## 3. Placeholder content or empty pages (2.1(a))

Search the code and metadata for placeholder strings, "coming soon" screens and dead links. Finish the feature or hide it completely.

## 4. In-app purchases not found or not working (2.1(b))

- Every product should be *Ready to Submit* and attached to the version you submit.
- The Paid Apps agreement, tax and banking must be active, otherwise products do not load in review.
- Tell the reviewer in Review Notes where each purchase appears in the app.

## 5. "Information Needed"

Apple sometimes pauses the review with numbered questions about your app, business model or hardware. Answer **every** question, numbered, in the Resolution Center. Add a screen recording if a flow is hard to find. No new build is needed unless asked.

## Reply skeleton

```text
Hello App Review Team,

Thank you for the review. We have addressed the issues in build <version> (<build>):

Guideline 2.1 - <short title>
- Issue: <one sentence, in Apple's terms>
- Change: <what we changed, where in the app>
- How to verify: <steps: open X > click Y>
```

More templates: [how to reply to App Review](how-to-reply-to-app-review.md).

## Check it before you submit

```bash
python3 skills/appstore-review/scripts/preflight.py MyApp.xcarchive      # placeholders, icons, Info.plist, metadata
python3 skills/appstore-review/scripts/explain.py rejection.txt           # paste Apple's message into a file
```

{% include cta.md %}
