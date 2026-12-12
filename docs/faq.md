---
layout: page
title: "App Store rejection FAQ: Guideline 2.1, 4.3, 5.1.1, ITMS-91053, sandbox, Developer ID"
description: "Answers to common App Store rejection questions: Guideline 2.1 App Completeness, ITMS-91053 Missing API declaration, Mac sandbox rejections, Developer ID vs Mac App Store, how to reply to App Review, and whether the kit works with Claude Code, Codex and Cursor."
permalink: /faq/
---

# App Store rejection FAQ

Short answers from the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit). Each links to a longer guide.

### How do I fix a Guideline 2.1 App Completeness rejection?
Guideline 2.1 is the catch-all for "the reviewer could not use your app". Reproduce the problem on a clean Mac or account with the newest OS, symbolicate the crash log, remove placeholder content, give the reviewer a demo account or demo mode, keep your servers up during review, and make sure in-app purchase products are attached to the version (2.1(b)). Then raise the build number, reply in App Store Connect with what changed, and resubmit. `python3 explain.py rejection.txt` drafts the reply. Longer guide: [Guideline 2.1](guideline-2-1.md).

### What is ITMS-91053 "Missing API declaration"?
It is an App Store Connect upload message: your code, or a third-party SDK, calls an API that Apple lists as a *required-reason API* (file timestamps, system boot time, disk space, active keyboards, UserDefaults) but the bundle's `PrivacyInfo.xcprivacy` has no approved reason for it. Add an `NSPrivacyAccessedAPITypes` entry with the category and a reason code (for example `CA92.1` for UserDefaults used only by your app), in the app and in each framework that needs one. `preflight.py` validates categories and reason codes and flags APIs you use but did not declare. Apple's article names iOS-family platforms; for macOS-only apps, check Apple's current wording. Guide: [privacy manifest and ITMS-91053](privacy-manifest-itms-91053.md).

### Why was my Mac app rejected for the sandbox (Guideline 2.4.5(i))?
Mac App Store apps must be sandboxed, and that includes every nested helper, login item and XPC service. Typical causes: a helper without `com.apple.security.app-sandbox`, entitlements the app does not use, `files.all`, a temporary exception, or `network.server` with no explanation. Remove what you do not need, switch to user-selected files plus security-scoped bookmarks, and explain the rest in Review Notes. Guide: [sandbox and Hardened Runtime](mac-sandbox-hardened-runtime.md).

### Developer ID vs Mac App Store: which one do I need, and do I need notarization?
They are two distribution channels. **Mac App Store:** App Review, sandbox required, Apple Distribution / Mac App Distribution signing, updates only through the store, in-app purchase for digital unlocks; notarization is not needed. **Developer ID (your own website):** no App Review, sandbox optional, Hardened Runtime and notarization required, your own updater (for example Sparkle). Many apps ship both from one codebase with separate targets. Guide: [notarization, Developer ID vs Mac App Store](notarization-developer-id-vs-mac-app-store.md).

### How do I reply to App Review?
Reply in the Resolution Center in App Store Connect, be specific, answer exactly what was asked, and say what you changed and how to verify it. If the reviewer misunderstood, explain how to reach the feature and attach a short screen recording. Do not ask for expedited review in the reply; use Apple's Contact Us form. Appeals go to the App Review Board, one per app. The kit has templates R1 (fixed), R2 (clarification), R3 (information) and A1 (appeal) in English and Chinese. Guide: [how to reply to App Review](how-to-reply-to-app-review.md).

### What does Guideline 4.3 Spam mean, and how do I respond?
4.3 targets several near-identical apps (4.3(a)) and categories full of look-alike apps (4.3(b)). Merge duplicates into one app with in-app purchases or settings, and describe what is genuinely different in your reply and Review Notes. Guide: [Guideline 4.3](guideline-4-3.md).

### Why was my app rejected under Guideline 5.1.1 (privacy)?
Common reasons: no privacy policy link in the app and in App Store Connect, a vague or empty purpose string, asking for data you do not need, and account creation without in-app account deletion. Write one specific sentence per permission and ask at the moment of use. Guide: [Guideline 5.1.1 purpose strings](guideline-5-1-1-purpose-strings.md).

### Is Sparkle allowed in the Mac App Store?
No. Guideline 2.4.5(vii) says Mac App Store apps are updated only through the Mac App Store. Keep Sparkle in your Developer ID build and exclude it from the App Store target; the checker flags the framework and the `SUFeedURL` key.

### Does it work with Claude Code, Codex and Cursor?
Yes. `./install.sh claude` installs it as a Claude Code skill, `codex` as a Codex skill with an AGENTS.md snippet, `cursor` adds a Cursor rule and skill to your app repo, `agents` uses the shared `~/.agents/skills` folder, and `all` does the first three user-level installs at once. The scripts are plain Python, so any other tool or your CI can run them too.

### Do I need to know Xcode internals?
No. Ask your AI tool; the skill tells it where to look and what to run.

### Is my code sent anywhere?
No. The scripts only read local files and print a report. No account, no API key, no network access.

### Does it run on Linux or Windows?
Yes, including GitHub Actions on Ubuntu. Signatures are parsed but not cryptographically verified there; run it on a Mac for `codesign --verify` and the quarantine check.

### Does passing mean approval?
No. App Review also judges design, business model and behavior. The kit removes the avoidable rejections.

### Where do the rules come from?
Apple's App Review Guidelines and developer documentation, paraphrased; every rule links to its source. Unverified points are marked "needs verification".

<script type="application/ld+json">
{
 "@context": "https://schema.org",
 "@type": "FAQPage",
 "mainEntity": [
  {
   "@type": "Question",
   "name": "How do I fix a Guideline 2.1 App Completeness rejection?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "Guideline 2.1 is the catch-all for \"the reviewer could not use your app\". Reproduce the problem on a clean Mac or account with the newest OS, symbolicate the crash log, remove placeholder content, give the reviewer a demo account or demo mode, keep your servers up during review, and make sure in-app purchase products are attached to the version (2.1(b)). Then raise the build number, reply in App Store Connect with what changed, and resubmit. python3 explain.py rejection.txt drafts the reply. Longer guide: Guideline 2.1."
   }
  },
  {
   "@type": "Question",
   "name": "What is ITMS-91053 \"Missing API declaration\"?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "It is an App Store Connect upload message: your code, or a third-party SDK, calls an API that Apple lists as a required-reason API (file timestamps, system boot time, disk space, active keyboards, UserDefaults) but the bundle's PrivacyInfo.xcprivacy has no approved reason for it. Add an NSPrivacyAccessedAPITypes entry with the category and a reason code (for example CA92.1 for UserDefaults used only by your app), in the app and in each framework that needs one. preflight.py validates categories and reason codes and flags APIs you use but did not declare. Apple's article names iOS-family platforms; for macOS-only apps, check Apple's current wording. Guide: privacy manifest and ITMS-91053."
   }
  },
  {
   "@type": "Question",
   "name": "Why was my Mac app rejected for the sandbox (Guideline 2.4.5(i))?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "Mac App Store apps must be sandboxed, and that includes every nested helper, login item and XPC service. Typical causes: a helper without com.apple.security.app-sandbox, entitlements the app does not use, files.all, a temporary exception, or network.server with no explanation. Remove what you do not need, switch to user-selected files plus security-scoped bookmarks, and explain the rest in Review Notes. Guide: sandbox and Hardened Runtime."
   }
  },
  {
   "@type": "Question",
   "name": "Developer ID vs Mac App Store: which one do I need, and do I need notarization?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "They are two distribution channels. Mac App Store: App Review, sandbox required, Apple Distribution / Mac App Distribution signing, updates only through the store, in-app purchase for digital unlocks; notarization is not needed. Developer ID (your own website): no App Review, sandbox optional, Hardened Runtime and notarization required, your own updater (for example Sparkle). Many apps ship both from one codebase with separate targets. Guide: notarization, Developer ID vs Mac App Store."
   }
  },
  {
   "@type": "Question",
   "name": "How do I reply to App Review?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "Reply in the Resolution Center in App Store Connect, be specific, answer exactly what was asked, and say what you changed and how to verify it. If the reviewer misunderstood, explain how to reach the feature and attach a short screen recording. Do not ask for expedited review in the reply; use Apple's Contact Us form. Appeals go to the App Review Board, one per app. The kit has templates R1 (fixed), R2 (clarification), R3 (information) and A1 (appeal) in English and Chinese. Guide: how to reply to App Review."
   }
  },
  {
   "@type": "Question",
   "name": "What does Guideline 4.3 Spam mean, and how do I respond?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "4.3 targets several near-identical apps (4.3(a)) and categories full of look-alike apps (4.3(b)). Merge duplicates into one app with in-app purchases or settings, and describe what is genuinely different in your reply and Review Notes. Guide: Guideline 4.3."
   }
  },
  {
   "@type": "Question",
   "name": "Why was my app rejected under Guideline 5.1.1 (privacy)?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "Common reasons: no privacy policy link in the app and in App Store Connect, a vague or empty purpose string, asking for data you do not need, and account creation without in-app account deletion. Write one specific sentence per permission and ask at the moment of use. Guide: Guideline 5.1.1 purpose strings."
   }
  },
  {
   "@type": "Question",
   "name": "Is Sparkle allowed in the Mac App Store?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "No. Guideline 2.4.5(vii) says Mac App Store apps are updated only through the Mac App Store. Keep Sparkle in your Developer ID build and exclude it from the App Store target; the checker flags the framework and the SUFeedURL key."
   }
  },
  {
   "@type": "Question",
   "name": "Does it work with Claude Code, Codex and Cursor?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "Yes. ./install.sh claude installs it as a Claude Code skill, codex as a Codex skill with an AGENTS.md snippet, cursor adds a Cursor rule and skill to your app repo, agents uses the shared ~/.agents/skills folder, and all does the first three user-level installs at once. The scripts are plain Python, so any other tool or your CI can run them too."
   }
  },
  {
   "@type": "Question",
   "name": "Do I need to know Xcode internals?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "No. Ask your AI tool; the skill tells it where to look and what to run."
   }
  },
  {
   "@type": "Question",
   "name": "Is my code sent anywhere?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "No. The scripts only read local files and print a report. No account, no API key, no network access."
   }
  },
  {
   "@type": "Question",
   "name": "Does it run on Linux or Windows?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "Yes, including GitHub Actions on Ubuntu. Signatures are parsed but not cryptographically verified there; run it on a Mac for codesign --verify and the quarantine check."
   }
  },
  {
   "@type": "Question",
   "name": "Does passing mean approval?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "No. App Review also judges design, business model and behavior. The kit removes the avoidable rejections."
   }
  },
  {
   "@type": "Question",
   "name": "Where do the rules come from?",
   "acceptedAnswer": {
    "@type": "Answer",
    "text": "Apple's App Review Guidelines and developer documentation, paraphrased; every rule links to its source. Unverified points are marked \"needs verification\"."
   }
  }
 ]
}
</script>

{% include cta.md %}
