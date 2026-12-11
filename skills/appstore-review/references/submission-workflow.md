# Submission workflow (first release and updates)

A step-by-step path with the checker at the right moments. Each step links to Apple.

## 0. One-time setup
1. Apple Developer Program membership (individual or organization) - https://developer.apple.com/programs/enroll/
2. Paid Apps agreement, tax and banking if you charge (see china-mainland.md section 5 for links).
3. Register the bundle ID and create the app record in App Store Connect. The bundle ID can't change after you upload a build (App information help).
4. EU DSA trader status declared (required before submitting a new app).

## 1. Build the right thing
- Separate App Store target/configuration if you also ship Developer ID (macos.md section 5).
- Info.plist: version (CFBundleShortVersionString, three integers), build number (CFBundleVersion, increments every upload), category (macOS), minimum OS, ITSAppUsesNonExemptEncryption, purpose strings for everything you access.
- Entitlements: sandbox on (macOS), nothing unused.
- PrivacyInfo.xcprivacy in the app and in each framework that needs it.
- Current Xcode: since 2026-04-28 uploads must be built with Xcode 26 or later using the 26 SDKs for iOS, iPadOS, tvOS, visionOS, watchOS (https://developer.apple.com/support/upcoming-requirements/requirement-20260428a). For macOS check the same page for any current requirement.

Run: `python3 scripts/preflight.py path/to/project`

## 2. Archive and inspect the archive
Product > Archive. Then run the checker on the archive - this is the closest thing to what Apple receives:
`python3 scripts/preflight.py ~/Library/Developer/Xcode/Archives/<date>/MyApp.xcarchive --lang zh`

Fix every FAIL. On a Mac, codesign and quarantine checks run automatically.

## 3. Upload
Organizer > Distribute App > App Store Connect. Wait for processing; answer export compliance if the encryption key is not set.

## 4. Fill the version page
- Screenshots (Mac 16:10 sizes, no alpha), description, keywords (100 bytes), support URL, privacy policy URL, copyright, What's New (updates).
- App Privacy label consistent with the manifest and policy.
- Age rating questions (updated system since 2026-01-31; see upcoming requirements).
- Pricing and availability; China mainland only if ICP/licences are in order.
- In-App Purchases attached to the version if new.

Run: `python3 scripts/preflight.py --metadata metadata.json --screenshots shots/`

## 5. App Review Information
Contact, demo account / demo mode, and Notes from `templates/review-notes.md`. Explain sensitive entitlements and permissions and how to reach every feature.

## 6. Submit and monitor
- Release option: manual, automatic, or scheduled.
- If rejected: SKILL.md Step 3, rejections.md, reply-templates.md. Reply in App Store Connect (Account Holder, Admin or App Manager role).
- Metadata-only rejection: fix the metadata and resubmit the same build.
- Urgent fix after release: Apple offers an expedited review request through its Contact Us form (do not ask for it in the Resolution Center reply).

## Update releases - short list
- [ ] CFBundleVersion increased; CFBundleShortVersionString bumped if user-visible change
- [ ] What's New describes significant changes (2.3.12); new features described in Notes for Review (2.3.1)
- [ ] New permissions have purpose strings and Review Notes
- [ ] New SDKs have privacy manifests; privacy label updated
- [ ] Checker run on the new archive
