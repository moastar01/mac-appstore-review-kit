---
layout: page
title: App Store Review Kit
description: Open-source App Store review and rejection-avoidance skill for Claude Code, Codex and Cursor. Preflight checker for Mac and iOS apps, rejection-letter explainer, 181 rules. Mac App Store first.
permalink: /
---

# App Store Review Kit

**Avoid App Store rejections before you submit.** An open-source (MIT) skill and preflight checker for **Claude Code, Codex and Cursor** that checks your Mac or iOS app against the **App Review Guidelines**, and explains **App Store rejections** and ITMS upload errors after the fact. Mac App Store first (sandbox, Hardened Runtime, Guideline 2.4.5), iOS too. Runs locally with Python 3.8+ and no dependencies.

<p align="center"><img src="https://raw.githubusercontent.com/moastar01/mac-appstore-review-kit/main/assets/demo.gif" alt="Terminal recording: preflight.py flags a sample Mac app, then explain.py reads a rejection letter and drafts the reply" width="100%"></p>

## What you get

- **Preflight checker** for .xcarchive, .app, .ipa and Xcode projects: sandbox and entitlements, signing, Hardened Runtime, Info.plist, privacy manifest, purpose strings, metadata and screenshots.
- **Rejection explainer:** paste a rejection email or ITMS error, get the guideline, a fix and a reply draft in English and Chinese.
- **181 rules** covering 105 guideline numbers, each with an Apple link.
- **Templates** for Review Notes, the privacy manifest and a GitHub Actions workflow.

{% include cta.md %}

## Guides

- [Guideline 2.1 App Completeness: how to fix the rejection](guideline-2-1.md)
- [Guideline 4.3 Spam: duplicate apps and saturated categories](guideline-4-3.md)
- [Guideline 4.2 Minimum Functionality](guideline-4-2-minimum-functionality.md)
- [Guideline 5.1.1 privacy and purpose strings](guideline-5-1-1-purpose-strings.md)
- [Privacy manifest and ITMS-91053 Missing API declaration](privacy-manifest-itms-91053.md)
- [Mac App Store sandbox, entitlements and Hardened Runtime](mac-sandbox-hardened-runtime.md)
- [Notarization, Developer ID vs Mac App Store](notarization-developer-id-vs-mac-app-store.md)
- [How to reply to App Review and appeal a rejection](how-to-reply-to-app-review.md)
- [Mac App Store submission checklist](mac-app-store-submission-checklist.md)
- [How this kit compares with similar projects](comparison.md)
- [FAQ](faq.md)
- [简体中文介绍](zh.md)
