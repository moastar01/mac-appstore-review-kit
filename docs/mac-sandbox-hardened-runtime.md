---
layout: page
title: "Mac App Store sandbox, entitlements and Hardened Runtime (Guideline 2.4.5)"
description: "Why Mac apps are rejected under Guideline 2.4.5: App Sandbox on helpers and login items, unused entitlements, temporary exceptions, files.all, Sparkle updaters, license keys and Hardened Runtime."
permalink: /mac-sandbox-hardened-runtime/
---

# Mac App Store sandbox, entitlements and Hardened Runtime

Guideline 2.4.5 lists the rules that apply only to the Mac App Store. Apple's text is on the [guidelines page](https://developer.apple.com/app-store/review/guidelines/#2.4.5); this is a summary from the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit).

## What 2.4.5 requires, in practice

| Item | In practice |
|---|---|
| (i) sandbox | [App Sandbox](https://developer.apple.com/documentation/security/app-sandbox) on the app **and every nested executable**: helpers, login items, XPC services, extensions. |
| (ii) packaging | Upload from Xcode technologies, one self-contained bundle, nothing installed in shared locations. |
| (iii) auto-launch | "Launch at login" must be an opt-in toggle, default off. No background process that keeps running after quit without consent. |
| (iv) code download | No downloading or installing other apps, kexts or code that adds features. |
| (v) root | No setuid, no privileged helper (SMJobBless), no admin-password prompts. |
| (vi) licensing | No license screen, serial numbers or own copy protection. Use In-App Purchase. |
| (vii) updates | Update only through the Mac App Store. No Sparkle in the App Store target. |
| (viii) technologies | Run on the shipping OS; no deprecated or optionally installed technologies such as Java. |
| (ix) localizations | All languages inside one bundle. |

## Ask for the minimum entitlements

- Files the user picks: `com.apple.security.files.user-selected.read-write` (or read-only).
- Outgoing network: `com.apple.security.network.client`. Incoming connections (`network.server`) need an explanation in Review Notes.
- Camera, microphone, contacts, location and similar need both the entitlement and a purpose string in Info.plist.
- Share data between your own app and helpers with an app group (`com.apple.security.application-groups`).

## What draws reviewer questions

- **Unused entitlements.** Remove everything the shipping build does not use and explain the non-obvious ones, naming the feature and how to trigger it.
- **Temporary exceptions** (`com.apple.security.temporary-exception.*`). Prefer user-selected access plus security-scoped bookmarks. If you keep one, App Store Connect asks for [App Sandbox information](https://developer.apple.com/help/app-store-connect/reference/app-uploads/app-sandbox-information) for each exception.
- **`com.apple.security.files.all`.** Expect scrutiny; justify it with the core feature or drop it.
- **Helpers.** Command-line helpers use `com.apple.security.app-sandbox` with `com.apple.security.inherit` and must not carry get-task-allow.
- **Login items.** On macOS 13 and later use [SMAppService](https://developer.apple.com/documentation/servicemanagement/smappservice) and a visible, default-off toggle.

## Keeping file access across launches

After the user picks a file or folder, create a bookmark with the `withSecurityScope` option, store it, resolve it on the next launch (recreate it if it is stale), and wrap use in `startAccessingSecurityScopedResource()` and `stopAccessingSecurityScopedResource()`. Apple documents the flow in [Accessing files from the macOS App Sandbox](https://developer.apple.com/documentation/security/accessing-files-from-the-macos-app-sandbox).

## Hardened Runtime

Hardened Runtime is **required for notarization** (Developer ID builds). Apple says it is not necessary for App Store apps but is best practice. If you enable it, keep the `com.apple.security.cs.*` exceptions minimal. See [notarization, Developer ID vs Mac App Store](notarization-developer-id-vs-mac-app-store.md).

## Check it automatically

```bash
python3 skills/appstore-review/scripts/preflight.py MyApp.xcarchive
python3 skills/appstore-review/scripts/explain.py --rule 2.4.5
```

The checker reads entitlements and the signature from the Mach-O binary, flags any nested helper that is not sandboxed, and warns about Sparkle, license-key UI and privileged helpers.

{% include cta.md %}
