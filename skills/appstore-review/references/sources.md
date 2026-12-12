# Official sources

Everything in this kit is based on these Apple pages. Checked on **2026-12-11**. App Review Guidelines on that day: **Last Updated: October 16, 2026**.

When a statement here and an Apple page disagree, Apple wins. Please open an issue.

## App Review
| Topic | URL |
|---|---|
| App Review Guidelines | https://developer.apple.com/app-store/review/guidelines/ |
| Mac App Store requirements (Guideline 2.4.5) | https://developer.apple.com/app-store/review/guidelines/#2.4.5 |
| Reply to App Review messages | https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/reply-to-app-review-messages/ |
| Contact App Review (incl. requesting a call) | https://developer.apple.com/help/app-review/after-submitting-for-review/contact-app-review/ |
| Appeal to the App Review Board | https://developer.apple.com/help/app-review/after-submitting-for-review/appeal-to-the-app-review-board/ |
| Manage a submission with unresolved issues | https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/manage-a-submission-with-unresolved-issues/ |
| Upcoming / current requirements (SDK, quarantine attribute, DSA...) | https://developer.apple.com/news/upcoming-requirements/ |
| SDK minimum requirement (Xcode 26, since 2026-04-28) | https://developer.apple.com/support/upcoming-requirements/requirement-20260428a |

## App Store Connect metadata
| Topic | URL |
|---|---|
| App information (name 2-30 chars, subtitle 30, privacy policy URL) | https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/ |
| Platform version information (description 4000, keywords 100 bytes, promo text 170, What's New 4000, support URL, copyright) | https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/ |
| App and compliance information (category, ICP filing, game approval number, permits) | https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-compliance-information/ |
| Screenshot specifications (Mac: 1280x800, 1440x900, 2560x1600, 2880x1800; no alpha; up to 10) | https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/ |
| Manage app privacy (privacy labels) | https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy/ |
| Encryption documentation | https://developer.apple.com/help/app-store-connect/manage-app-information/determine-and-upload-app-encryption-documentation/ |
| Export compliance documentation (incl. France) | https://developer.apple.com/help/app-store-connect/reference/app-information/export-compliance-documentation-for-encryption/ |
| EU Digital Services Act trader requirements | https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/ |
| Agreements | https://developer.apple.com/help/app-store-connect/manage-agreements/sign-and-update-agreements/ |
| Tax information | https://developer.apple.com/help/app-store-connect/manage-tax-information/provide-tax-information/ |
| Banking information | https://developer.apple.com/help/app-store-connect/manage-banking-information/enter-banking-information/ |
| Enrollment (individual vs organization; individual seller name = legal name) | https://developer.apple.com/programs/enroll/ |

## macOS
| Topic | URL |
|---|---|
| App Sandbox ("To distribute a macOS app through the Mac App Store, you must enable the App Sandbox capability.") | https://developer.apple.com/documentation/security/app-sandbox |
| Accessing files from the macOS App Sandbox (containers, user-selected files, security-scoped bookmarks) | https://developer.apple.com/documentation/security/accessing-files-from-the-macos-app-sandbox |
| Embedding a command-line tool in a sandboxed app (app-sandbox + inherit; get-task-allow incompatible) | https://developer.apple.com/documentation/xcode/embedding-a-helper-tool-in-a-sandboxed-app |
| Hardened Runtime | https://developer.apple.com/documentation/security/hardened-runtime |
| Notarizing macOS software ("not required" for Mac App Store) | https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution |
| SMAppService (login items, macOS 13+) | https://developer.apple.com/documentation/servicemanagement/smappservice |
| Apple Events entitlement | https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.security.automation.apple-events |
| App groups entitlement (group.<name> or <TeamID>.<name> on macOS) | https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.security.application-groups |
| LSApplicationCategoryType | https://developer.apple.com/documentation/bundleresources/information-property-list/lsapplicationcategorytype |
| LSMinimumSystemVersion | https://developer.apple.com/documentation/bundleresources/information-property-list/lsminimumsystemversion |

## Info.plist and privacy
| Topic | URL |
|---|---|
| Protected resources (all NS*UsageDescription keys and their platforms) | https://developer.apple.com/documentation/bundleresources/protected-resources |
| CFBundleShortVersionString (three period-separated integers) | https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring |
| CFBundleVersion (one to three integers; increment for every macOS distribution) | https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion |
| ITSAppUsesNonExemptEncryption | https://developer.apple.com/documentation/bundleresources/information-property-list/itsappusesnonexemptencryption |
| Privacy manifest files | https://developer.apple.com/documentation/bundleresources/privacy-manifest-files |
| Describing use of required reason API | https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api |
| NSPrivacyAccessedAPIType (categories, APIs, reason codes) | https://developer.apple.com/documentation/bundleresources/app-privacy-configuration/nsprivacyaccessedapitypes/nsprivacyaccessedapitype |

## Added in 0.2.0
| Topic | Link |
|---|---|
| App Sandbox information (temporary exceptions) | https://developer.apple.com/help/app-store-connect/reference/app-uploads/app-sandbox-information |
| Program enrollment (individual vs organization) | https://developer.apple.com/help/account/membership/program-enrollment/ |
| App transfer overview | https://developer.apple.com/help/app-store-connect/transfer-an-app/overview-of-app-transfer |
| Supporting IPv6-only networks | https://developer.apple.com/support/ipv6/ |
| Reopening windows (applicationShouldHandleReopen) | https://developer.apple.com/documentation/appkit/nsapplicationdelegate/applicationshouldhandlereopen(_:hasvisiblewindows:) |
| Account deletion | https://developer.apple.com/support/offering-account-deletion-in-your-app/ |
| Human Interface Guidelines: Privacy | https://developer.apple.com/design/human-interface-guidelines/privacy |

The full per-rule links are in ../data/rules.json.

## Not verified in this release (needs verification / 需核实)
- Whether App Store Connect enforces required-reason declarations for **macOS** apps (Apple's article lists iOS, iPadOS, tvOS, visionOS and watchOS).
- Complete list of upload-validation error codes (ITMS-xxxxx). The kit does not maintain one. The docs site names only four well-known privacy ones (ITMS-91053 Missing API declaration, ITMS-91061 Missing privacy manifest, ITMS-91056 Invalid privacy manifest, ITMS-90683 Missing purpose string), as they appear in App Store Connect messages; Apple's pages on required-reason APIs and privacy manifests are the authority for what they require.
- China mainland encryption/export rules beyond what App Store Connect asks.
- Whether App Review accepts a specific temporary-exception or com.apple.security.files.all use (Apple documents what to submit, not what gets approved).

## Verified in 0.2.0 (previously "needs verification")
- Temporary exception entitlements: App Store Connect asks for "App Sandbox information" per exception (entitlement key + usage information: how to assess it, why it's needed, what it enables, array values, Feedback Assistant bug ID when it works around a missing sandbox feature). https://developer.apple.com/help/app-store-connect/reference/app-uploads/app-sandbox-information
- Enrollment: individuals and sole proprietors / single-person businesses enroll as individuals and their legal name is shown as the seller; organizations must be legal entities with a D-U-N-S number; DBAs and trade names are not accepted. https://developer.apple.com/help/account/membership/program-enrollment/ (中文 https://developer.apple.com/cn/help/account/membership/program-enrollment/)
- com.apple.security.files.bookmarks.app-scope: listed in Apple's archived Entitlement Key Reference; the current documentation has no page for it. https://developer.apple.com/library/archive/documentation/Miscellaneous/Reference/EntitlementKeyReference/Chapters/EnablingAppSandbox.html
- IPv6-only networks: https://developer.apple.com/support/ipv6/
