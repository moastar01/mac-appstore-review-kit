# macOS: Mac App Store specifics

Most Mac rejections come from four places: **sandbox and entitlements**, **things a Mac app does outside its window** (login items, helpers, updaters, other apps), **distribution confusion** (Developer ID vs Mac App Store), and **metadata written for iPhone**. This file covers each with what Apple says and what to do.

## 1. What Guideline 2.4.5 requires (Mac App Store only)

Source: https://developer.apple.com/app-store/review/guidelines/#2.4.5 (paraphrased; read the original for exact wording)

| Item | Requirement | What it means in practice |
|---|---|---|
| (i) | Appropriately sandboxed; follow macOS File System Documentation; use proper APIs to modify other apps' data | App Sandbox on for the app and every nested executable. Read/write user files only through user selection, standard folders you have entitlements for, or app groups. |
| (ii) | Packaged and submitted with Xcode technologies; no third-party installers; self-contained single bundle; no installing code/resources in shared locations | Upload from Xcode / Transporter / altool replacement. No .pkg-style installers, no writing into /Library or /usr/local. |
| (iii) | No auto-launch or code at startup/login **without consent**; no processes that keep running after quit **without consent**; don't add Dock icons or desktop shortcuts automatically | "Launch at login" must be an opt-in toggle, default off. Background agents only with consent. |
| (iv) | No downloading/installing standalone apps, kexts, additional code or resources that add functionality or significantly change the app | No plug-in marketplaces that download executable code; content downloads are fine. |
| (v) | No root escalation, no setuid | No SMJobBless privileged helpers, no AuthorizationExecuteWithPrivileges, no sudo. |
| (vi) | No license screen at launch, no license keys, no own copy protection | Remove serial-number UI from the App Store build. Unlocks go through In-App Purchase (3.1.1). |
| (vii) | Updates only through the Mac App Store | Remove Sparkle or any updater from the App Store target (keep it for your Developer ID build). |
| (viii) | Run on the currently shipping OS; no deprecated or optionally installed technologies (e.g. Java) | Test on the current macOS release; don't require users to install runtimes. |
| (ix) | All localizations in a single bundle | No per-language downloads. |

Also relevant to Mac: 2.5.1 (public APIs only), 2.5.2 (self-contained, no reading/writing outside the container, no downloading code), 2.5.14 (consent and clear indication when recording user activity, including screen and other user inputs).

## 2. App Sandbox and entitlements

Apple: "To distribute a macOS app through the Mac App Store, you must enable the App Sandbox capability." (https://developer.apple.com/documentation/security/app-sandbox)

### Ask for the minimum

| Need | Entitlement | Purpose string |
|---|---|---|
| Open/save files the user picks | com.apple.security.files.user-selected.read-only / .read-write | - |
| Downloads folder | com.apple.security.files.downloads.read-only / .read-write | - |
| Pictures / Music / Movies folders | com.apple.security.assets.pictures / music / movies .read-only / .read-write | - |
| Outgoing network | com.apple.security.network.client | - |
| Incoming connections (local server, P2P) | com.apple.security.network.server | Explain in Review Notes |
| Camera | com.apple.security.device.camera | NSCameraUsageDescription |
| Microphone | com.apple.security.device.audio-input (Apple also documents com.apple.security.device.microphone) | NSMicrophoneUsageDescription |
| Contacts / Calendars / Location / Photos | com.apple.security.personal-information.addressbook / calendars / location / photos-library | NSContactsUsageDescription / NSCalendarsFullAccessUsageDescription (or write-only) / NSLocationUsageDescription / NSPhotoLibraryUsageDescription |
| USB / Bluetooth / Print | com.apple.security.device.usb / device.bluetooth / print | NSBluetoothAlwaysUsageDescription for Bluetooth |
| Share data between your own apps/helpers | com.apple.security.application-groups (group.<name> or <TeamID>.<name>) | - |
| Send Apple events to other apps | com.apple.security.automation.apple-events (+ scripting targets / temporary exception for sandboxed apps; needs verification for your case) | NSAppleEventsUsageDescription |

Entitlement reference pages: https://developer.apple.com/documentation/bundleresources/entitlements

### What draws questions
- **Unused entitlements.** Reviewers can ask what each entitlement is for. Remove anything the shipping build doesn't use, and explain non-obvious ones (network.server, apple-events, files.all, temporary exceptions) in Review Notes: which feature, how to trigger it.
- **Temporary exceptions** (com.apple.security.temporary-exception.*). These punch holes in the sandbox. Prefer user-selected access + bookmarks. If you keep one, App Store Connect asks for **App Sandbox information** for each exception: the entitlement key and usage information (how to assess it, why the app needs it, what it enables, each array value, and a Feedback Assistant bug ID if it works around a missing sandbox feature) - https://developer.apple.com/help/app-store-connect/reference/app-uploads/app-sandbox-information. Whether a given exception is approved is App Review's call.
- **com.apple.security.files.all.** Apple documents it as access to all files. Expect scrutiny; justify with the core feature or drop it.
- **Hardened Runtime exceptions** (com.apple.security.cs.*). Hardened Runtime "isn't necessary for App Store apps but is best practice" (Apple, helper-tool article). If you enable it, keep exceptions minimal.

### Keep file access across launches: security-scoped bookmarks
Source: https://developer.apple.com/documentation/security/accessing-files-from-the-macos-app-sandbox

1. After the user picks a file/folder, create bookmark data with the **withSecurityScope** option (add **securityScopeAllowOnlyReadAccess** if you only read).
2. Store the bookmark data (e.g. in your container).
3. Next launch: resolve with **withSecurityScope**; if **bookmarkDataIsStale** is true, recreate and store it again.
4. Call **startAccessingSecurityScopedResource()** before using the URL and **stopAccessingSecurityScopedResource()** when done.

Generic Swift (written for this kit, not taken from any app):

```swift
import Foundation

enum FolderAccess {
    static func save(_ url: URL, key: String) throws {
        let data = try url.bookmarkData(options: [.withSecurityScope],
                                        includingResourceValuesForKeys: nil, relativeTo: nil)
        UserDefaults.standard.set(data, forKey: key)   // remember: UserDefaults is a required-reason API (CA92.1)
    }

    static func withAccess<T>(key: String, _ body: (URL) throws -> T) throws -> T? {
        guard let data = UserDefaults.standard.data(forKey: key) else { return nil }
        var stale = false
        let url = try URL(resolvingBookmarkData: data, options: [.withSecurityScope],
                          relativeTo: nil, bookmarkDataIsStale: &stale)
        if stale { try save(url, key: key) }
        guard url.startAccessingSecurityScopedResource() else { return nil }
        defer { url.stopAccessingSecurityScopedResource() }
        return try body(url)
    }
}
```

Apple notes you only need security-scoped bookmarks when access must survive the app quitting and relaunching. Older guides also required a com.apple.security.files.bookmarks.app-scope entitlement; it is still listed in Apple's [archived Entitlement Key Reference](https://developer.apple.com/library/archive/documentation/Miscellaneous/Reference/EntitlementKeyReference/Chapters/EnablingAppSandbox.html) but the current documentation has no page for it. Keeping it is harmless if Xcode adds it.

### Containers changed in macOS 14
Since macOS 14 the system associates the container with your code signature and asks the user before another app enters it (same article). If you change signing identity or team, test the upgrade path from your previous version.

## 3. Helpers, login items, XPC services, extensions
- Every executable inside the bundle needs its own signature and, for the Mac App Store, its own sandbox entitlement. Command-line helper tools use **com.apple.security.app-sandbox + com.apple.security.inherit** and must not carry get-task-allow (Apple: the two are incompatible). Source: https://developer.apple.com/documentation/xcode/embedding-a-helper-tool-in-a-sandboxed-app
- Login items: on macOS 13+ use **SMAppService** (https://developer.apple.com/documentation/servicemanagement/smappservice). Show a "Launch at login" toggle, default off, enable only when the user turns it on (2.4.5(iii)). Mention it in Review Notes.
- Privileged helpers (SMJobBless, launchd daemons running as root) conflict with 2.4.5(v); keep them for a Developer ID edition.

## 4. Menu bar apps, permissions and "invisible" features
- **Menu bar only apps** (LSUIElement): make sure a reviewer can find the app. Say in Review Notes: "The app lives in the menu bar (icon looks like ...). Click it to ...". Provide a way to quit and to open settings.
- **Accessibility, Input Monitoring, Screen Recording**: these are user-granted privacy permissions. Ask only when the feature is used, explain in the UI why, and describe in Review Notes how to grant them in System Settings. Apps that record or log user activity (screen, keystrokes, clipboard history and similar) need explicit consent and a clear indication (2.5.14). Whether a specific sandboxed use is accepted needs verification; describe it honestly rather than hiding it (2.5.19 forbids hidden or undocumented features).
- **Clipboard / file-shelf style utilities**: state what is stored, where (local only?), for how long, and how to clear it; reflect that in the privacy policy and privacy label.

## 5. Mac App Store vs Developer ID (outside the store)

| | Mac App Store | Developer ID (your website) |
|---|---|---|
| Review | App Review against the guidelines | No App Review; automated notarization |
| Sandbox | Required | Optional |
| Hardened Runtime | Not required | Required for notarization |
| Notarization | Not required ("the App Store submission process already includes equivalent security checks") | Required for software built after June 1, 2019 (macOS 10.15+) |
| Signing identity | Apple Distribution / Mac App Distribution (3rd Party Mac Developer Application) + Mac Installer Distribution for the package | Developer ID Application (+ Developer ID Installer for pkg) |
| Updates | Mac App Store only | Your own (e.g. Sparkle) |
| Payments for digital features | In-App Purchase (3.1.1) | Anything |

Sources: notarization article https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution ; guideline 2.4.5.

**Shipping both from one codebase** is common. Use a separate target or build configuration with its own entitlements, Info.plist and compile flags (e.g. an APP_STORE flag) so the App Store build has no updater, no license-key UI, no privileged helper and sandbox on. Run the checker on **both** archives.

Notarization tooling note: Apple's notary service no longer accepts altool or Xcode 13 and earlier (since 2023-11-01); use notarytool or Xcode 14+.

## 6. Upload hygiene (Mac)
- **No com.apple.quarantine attribute** anywhere in the bundle. Since 2025-02-18 App Store Connect requires removing it (https://developer.apple.com/news/upcoming-requirements/). Typical cause: copying in a downloaded framework or resource. Fix: **xattr -dr com.apple.quarantine MyApp.app** before signing, or remove it from source files.
- **LSApplicationCategoryType** set (Apple's sample notes that setting App Category "avoids a warning when you build for distribution"); keep it consistent with the App Store Connect primary category.
- **CFBundleVersion** increases for every upload; Apple: "For macOS apps, increment the build version before you distribute a build."
- **LSMinimumSystemVersion** reflects what you test.
- App icon from the asset catalog including 512pt @2x (1024 px).
- Build Universal (arm64 + x86_64) unless you intend to drop Intel.

## 7. Mac metadata pitfalls
- Screenshots must be Mac screenshots at 16:10: 1280x800, 1440x900, 2560x1600 or 2880x1800, no transparency (see metadata-and-screenshots.md).
- Description and screenshots should talk about Mac interactions (menu bar, keyboard shortcuts, drag and drop, windows), not "tap" and iPhone frames (2.3.10, 2.3.3).
- Don't make the app or icon look like Finder or other Apple apps (5.2.5).
