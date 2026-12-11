# Privacy: purpose strings, privacy manifest, required-reason APIs, privacy labels

## 1. Purpose strings (NS*UsageDescription)
Source: https://developer.apple.com/documentation/bundleresources/protected-resources and Guideline 5.1.1(ii): "Ensure your purpose strings clearly and completely describe your use of the data."

Rules of thumb:
- One sentence: **what** you access + **which feature** + **benefit**. "Lets you attach photos from your library to a note." not "Needs photo access."
- Localize it (InfoPlist.strings / string catalog) for every language you ship.
- Ask at the moment the feature is used, not at launch. Provide an alternative if the user declines (5.1.1(iv)).
- Prefer pickers that need no permission (photo picker, open panel, share sheet) - 5.1.1(iii) recommends out-of-process pickers.

Keys that exist only on macOS (Apple docs): NSAppleEventsUsageDescription, NSDesktopFolderUsageDescription, NSDocumentsFolderUsageDescription, NSDownloadsFolderUsageDescription, NSNetworkVolumesUsageDescription, NSRemovableVolumesUsageDescription, NSSystemAdministrationUsageDescription, NSAppDataUsageDescription, NSAppBundlesUsageDescription, NSAudioCaptureUsageDescription, NSFileProviderDomainUsageDescription, NSFileProviderPresenceUsageDescription.

Keys that are **not** documented for macOS but often copied from iOS: NSLocationWhenInUseUsageDescription, NSLocationAlwaysAndWhenInUseUsageDescription, NSPhotoLibraryAddUsageDescription, NSFaceIDUsageDescription, NSUserTrackingUsageDescription. On macOS, location uses NSLocationUsageDescription.

The checker flags empty / placeholder / very short strings, keys documented for another platform, and entitlements or APIs without a matching string.

## 2. Privacy manifest (PrivacyInfo.xcprivacy)
Source: https://developer.apple.com/documentation/bundleresources/privacy-manifest-files

Top-level keys:
| Key | Type | Meaning |
|---|---|---|
| NSPrivacyTracking | Boolean | Whether the app/SDK uses data for tracking |
| NSPrivacyTrackingDomains | Array of strings | Domains used for tracking (needed if tracking is true) |
| NSPrivacyCollectedDataTypes | Array of dicts | Data types collected (should match your App Store privacy label) |
| NSPrivacyAccessedAPITypes | Array of dicts | Required-reason API categories and reasons |

Template: `templates/PrivacyInfo.xcprivacy`. Add it in Xcode with File > New > File > App Privacy and make sure it is a member of the app target (and of each framework/extension target that needs one).

## 3. Required-reason APIs
Source: https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api

Apple: "Starting May 1, 2024, apps that don't describe their use of required reason API in their privacy manifest file aren't accepted by App Store Connect." The article names iOS, iPadOS, tvOS, visionOS and watchOS. **For macOS-only apps, enforcement needs verification**; adding an accurate manifest costs nothing and is recommended.

Each bundle with an executable or dynamic library that uses such an API needs its own manifest; an SDK cannot rely on the app's manifest.

| Category (NSPrivacyAccessedAPIType) | Example APIs (see Apple for the full list) | Reason codes |
|---|---|---|
| NSPrivacyAccessedAPICategoryFileTimestamp | creationDate, modificationDate, fileModificationDate, contentModificationDateKey, creationDateKey, stat, fstat, lstat, fstatat, getattrlist family | DDA9.1 display timestamps to the user (not sent off-device) · C617.1 files inside app/app-group/CloudKit container · 3B52.1 files the user granted access to · 0A2A.1 third-party SDK wrapper only |
| NSPrivacyAccessedAPICategorySystemBootTime | systemUptime, mach_absolute_time() | 35F9.1 measure elapsed time / timers · 8FFB.1 absolute timestamps for in-app events · 3D61.1 optional user-submitted bug report |
| NSPrivacyAccessedAPICategoryDiskSpace | volumeAvailableCapacityKey (+ ForImportantUsage / ForOpportunisticUsage), volumeTotalCapacityKey, systemFreeSize, systemSize, statfs, statvfs, fstatfs, fstatvfs, getattrlist family | 85F4.1 display disk space to the user · E174.1 check space before writing / clean up when low · 7D9E.1 optional bug report · B728.1 health research apps |
| NSPrivacyAccessedAPICategoryActiveKeyboards | activeInputModes | 3EC4.1 custom keyboard apps · 54BD.1 customize UI based on active keyboards |
| NSPrivacyAccessedAPICategoryUserDefaults | UserDefaults | CA92.1 app-only data · 1C8F.1 same App Group · C56D.1 third-party SDK wrapper only · AC6B.1 MDM managed configuration keys |

Read the full condition for each code on Apple's page before declaring it; many forbid sending the data off-device. Codes 0A2A.1 and C56D.1 may only be declared by third-party SDKs.

Common app-level declarations: **CA92.1** (almost every app uses UserDefaults), **C617.1** or **3B52.1** (file timestamps), **35F9.1** (timers / elapsed time), **E174.1** (checking free space before writing).

The checker validates categories and codes, flags SDK-only codes in an app manifest, and does a **heuristic** scan of source (project mode) or binary strings (.app mode) to find categories you use but did not declare.

## 4. App Store privacy label ("App Privacy" in App Store Connect)
Source: https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy/

- Declare data collected by you **and** your third-party SDKs.
- Keep it consistent with NSPrivacyCollectedDataTypes, your privacy policy and what the app actually does. Mismatches are a frequent 5.1.1 / 5.1.2 problem.
- "Data not collected" is valid only if nothing leaves the device in identifiable form; local-only processing is not collection, but check Apple's definitions on the page above.

## 5. Privacy policy
5.1.1(i): every app needs a privacy policy link in App Store Connect **and** an easily accessible link inside the app. It must say what is collected, how, all uses, third parties, retention/deletion, and how to revoke consent / request deletion. App Store Connect requires the Privacy Policy URL for iOS and macOS apps.

## 6. Accounts
- If the app doesn't need an account for significant account-based features, let people use it without login (5.1.1(v)).
- If the app supports account creation, it must offer account deletion **inside the app** (5.1.1(v)).
- If you offer third-party/social login for the primary account, also offer an equivalent login with limited data collection and private email (Sign in with Apple qualifies), unless an exception in 4.8 applies.
