---
layout: page
title: "ITMS-91053 Missing API declaration: fix your privacy manifest (PrivacyInfo.xcprivacy)"
description: "What ITMS-91053 Missing API declaration means, which required-reason APIs need a reason code in PrivacyInfo.xcprivacy (UserDefaults, file timestamp, disk space, boot time, keyboards), and how to fix ITMS-91061 and ITMS-91056."
permalink: /privacy-manifest-itms-91053/
---

# ITMS-91053 Missing API declaration and the privacy manifest

**ITMS-91053 "Missing API declaration"** is an App Store Connect message telling you that your code, or a third-party SDK inside your app, uses an API on Apple's *required-reason API* list, but the bundle's **privacy manifest** (`PrivacyInfo.xcprivacy`) does not declare an approved reason. Apple's reference is [Describing use of required reason API](https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api); a how-to is [TN3183](https://developer.apple.com/documentation/technotes/tn3183-adding-required-reason-api-entries-to-your-privacy-manifest).

## The five categories and their reason codes

| Category (NSPrivacyAccessedAPIType) | Typical APIs | Reason codes |
|---|---|---|
| `NSPrivacyAccessedAPICategoryUserDefaults` | UserDefaults | CA92.1 app-only data · 1C8F.1 same App Group · C56D.1 SDK wrapper only · AC6B.1 MDM keys |
| `NSPrivacyAccessedAPICategoryFileTimestamp` | creationDate, modificationDate, stat, fstat, lstat | DDA9.1 show to user · C617.1 files in app container · 3B52.1 files the user granted · 0A2A.1 SDK wrapper only |
| `NSPrivacyAccessedAPICategorySystemBootTime` | systemUptime, mach_absolute_time() | 35F9.1 elapsed time and timers · 8FFB.1 timestamps for in-app events · 3D61.1 optional bug report |
| `NSPrivacyAccessedAPICategoryDiskSpace` | volumeAvailableCapacityKey, systemFreeSize, statfs | 85F4.1 show to user · E174.1 check space before writing · 7D9E.1 optional bug report · B728.1 health research apps |
| `NSPrivacyAccessedAPICategoryActiveKeyboards` | activeInputModes | 3EC4.1 custom keyboards · 54BD.1 adapt UI to active keyboards |

Read the full condition for each code on Apple's page before you declare it. Several forbid sending the data off the device, and some codes may only be declared by third-party SDKs.

## A minimal manifest

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>NSPrivacyTracking</key><false/>
  <key>NSPrivacyTrackingDomains</key><array/>
  <key>NSPrivacyCollectedDataTypes</key><array/>
  <key>NSPrivacyAccessedAPITypes</key>
  <array>
    <dict>
      <key>NSPrivacyAccessedAPIType</key>
      <string>NSPrivacyAccessedAPICategoryUserDefaults</string>
      <key>NSPrivacyAccessedAPITypeReasons</key>
      <array><string>CA92.1</string></array>
    </dict>
  </array>
</dict>
</plist>
```

In Xcode: File > New > File > App Privacy, and make the file a member of the app target. **Each bundle** (app, framework, extension) that uses such an API needs its own manifest; an SDK cannot rely on the app's manifest. Keep `NSPrivacyCollectedDataTypes` consistent with your App Store privacy label.

## Fix checklist

1. Read the upload message: it names the API category.
2. Find who uses it: your code, or a framework (check the binary strings, or ask the SDK vendor for an updated version).
3. Add the category and the reason code that matches **your actual use**.
4. Rebuild, bump the build number and upload again. No reply to App Review is needed for an upload error.

## Related upload errors

- **ITMS-91061 Missing privacy manifest:** a third-party SDK on Apple's list ships without a privacy manifest. Update the SDK to a version that includes one.
- **ITMS-91056 Invalid privacy manifest:** this usually means the manifest file is malformed or uses keys or values Apple does not recognize. Validate the structure and the reason codes.

## Macs

Apple's article names the iOS-family platforms. Whether enforcement applies to a macOS-only app should be checked against Apple's current wording; adding an accurate manifest costs nothing.

## Check it automatically

```bash
python3 skills/appstore-review/scripts/preflight.py MyApp.xcarchive     # validates categories and reason codes, finds undeclared use
python3 skills/appstore-review/scripts/explain.py upload-error.txt        # paste the ITMS message into a file
```

{% include cta.md %}
