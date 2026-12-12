---
layout: page
title: "Guideline 4.2 Minimum Functionality rejection: web wrappers and thin apps"
description: "Why App Store Guideline 4.2 Minimum Functionality rejects web wrapper and thin apps, and how to add native value and explain it to App Review."
permalink: /guideline-4-2-minimum-functionality/
---

# Guideline 4.2 Minimum Functionality

Guideline 4.2 rejects apps that feel like a repackaged website or a single trivial feature. Apple's text is on the [guidelines page](https://developer.apple.com/app-store/review/guidelines/#4.2). This summary comes from the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit).

## Signs the reviewer saw

- Most of the UI is a web view (WKWebView) showing your website.
- One small feature, or content that works as well in Safari.
- A marketing page, a link collection or an aggregator (4.2.2).
- An app generated from a commercial template (4.2.6) unless the content owner submits it.

## How to fix it

1. **Count the native features.** What can the app do that your website cannot? Offline use, notifications, system integration, widgets, Shortcuts, keyboard shortcuts and menu bar items on a Mac all count as app-like.
2. **Add real functionality** rather than more links.
3. **Explain it** in your reply and in Review Notes: name each native feature and how to reach it.
4. **Check the metadata** so the screenshots show the native features, not the website.

## Reply

Use the clarification template (R2) first, then fix and resubmit if needed. See [how to reply to App Review](how-to-reply-to-app-review.md).

## Look up the rules in the kit

```bash
python3 skills/appstore-review/scripts/explain.py --rule 4.2
```

{% include cta.md %}
