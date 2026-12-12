---
layout: page
title: "How to reply to App Review and appeal an App Store rejection"
description: "How to answer an App Store rejection in App Store Connect: reply templates for fixed, clarification and information requests, when to appeal to the App Review Board, and what not to write."
permalink: /how-to-reply-to-app-review/
---

# How to reply to App Review and appeal a rejection

Decide first what kind of reply you need. This guide summarizes Apple's own advice from its *Contact App Review* and *Appeal to the App Review Board* pages (see [App Review](https://developer.apple.com/app-store/review/)); the templates come from the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit).

## Pick the right reply

| Situation | What to do | Template |
|---|---|---|
| The reviewer is right | Fix, upload a new build if the binary changed, reply briefly with what changed, resubmit | R1 |
| The reviewer misunderstood | Explain how to reach the feature, attach screenshots or a short screen recording, ask them to re-check | R2 |
| The reviewer asked questions ("Information Needed") | Answer exactly what was asked, numbered | R3 |
| You comply and clarification did not work | Appeal to the App Review Board, once per app, covering all cited guidelines | A1 |

Metadata-only rejections are fixed by editing the metadata and resubmitting the **same build**.

## Write it well

- Be **specific**: name the exact feature, guideline or step.
- One section per guideline, short and numbered.
- Say what changed and **how to verify** it ("open X > click Y").
- Do not use the reply to appeal or to ask for expedited review. Use Apple's Contact Us forms for those.
- You can request a call from the reply window; give your time zone and preferred language.

## A fixed-and-resubmitted reply (R1)

```text
Hello App Review Team,

Thank you for the review. We have addressed the issues in build <version> (<build>):

Guideline <x.y.z> - <short title>
- Issue: <one sentence, in Apple's terms>
- Change: <what we changed, where in the app>
- How to verify: <steps: open X > click Y > ...>

We have also updated the Review Notes accordingly. Please let us know if anything else is needed.

Best regards,
<name>
```

## A good appeal and a bad one

Apple's own example of a good appeal says the demo account and setup steps are in App Review Information, with screenshots. A bad one says "this app is important to my business, please take another look". Cite the guideline and explain, point by point, how the app complies.

## Let the kit draft it

```bash
pbpaste | python3 skills/appstore-review/scripts/explain.py - --app "My App" --app-version "1.2.0 (42)"
```

The explainer matches the message to the guideline and writes a reply draft in English and Chinese. Fill in the angle brackets with what you actually changed. Full templates (R1, R2, R3, A1, entitlement justification) are in [reply-templates.md](https://github.com/moastar01/mac-appstore-review-kit/blob/main/skills/appstore-review/references/reply-templates.md).

Related: [Guideline 2.1](guideline-2-1.md), [Guideline 4.3](guideline-4-3.md).

{% include cta.md %}
