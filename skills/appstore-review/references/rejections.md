# Rejection playbook

How to read a rejection, what each common guideline usually means for a Mac or iOS indie app, how to fix it, and which reply template to use. Guideline text: https://developer.apple.com/app-store/review/guidelines/ (numbers below are anchors, e.g. #2.4.5).

**Fast path:** save Apple's message to a file and run `python3 scripts/explain.py rejection.txt --lang zh`. It identifies the guideline(s), says whether you need a new build, and drafts the reply in English and Chinese. The table below is the human-readable summary; the full 181-rule library is `data/rules.json`.

**Decision rule**
- Reviewer is right -> fix, reply briefly with what changed, resubmit (template R1).
- Reviewer misunderstood -> clarify with steps, screenshots or a video, ask them to re-check (template R2).
- Reviewer needs info -> answer exactly what was asked (template R3).
- You comply and clarification failed -> appeal to the App Review Board (template A1). Apple asks you to reply in App Store Connect first.

| Guideline | What it usually means | Fix | Reply |
|---|---|---|---|
| **2.1** App Completeness | Crash, broken flow, placeholder content, backend down, login with no demo account | Reproduce on a clean machine/account and the current OS; remove placeholders; provide demo account or demo mode; keep servers on during review | R1 (or R3 for demo account) |
| **2.1** Information Needed | Reviewer asks how something works, business model, permissions | Answer every question, numbered | R3 |
| **2.3.1 / 2.3.3** Metadata accuracy, screenshots | Screenshots don't show the app in use, show features not in the build, or the Notes are generic | Re-shoot from the shipping build; describe new features specifically in Notes | R1 (metadata-only: resubmit same build) |
| **2.3.7** Keywords / name | Prices, competitor or trademark terms, stuffing | Remove; rewrite keywords | R1 |
| **2.3.10** Other platforms | "Android", other store badges, iPhone frames for a Mac app | Remove from app and metadata | R1 |
| **2.4.5(i)** Sandbox / entitlements | Entitlement not justified, temporary exception, file access outside container | Remove unused entitlements; switch to user-selected + bookmarks; explain each remaining one with the feature and steps | R1 or R2 (with justification table) |
| **2.4.5(iii)** Launch at login / background | Auto-launch without consent, process keeps running after quit | Opt-in toggle default off (SMAppService), quit really quits or ask the user | R1 |
| **2.4.5(vi)/(vii)** License keys / updater | Serial-number UI, Sparkle or custom updater in App Store build | Separate App Store target; IAP for unlocks | R1 |
| **2.4.5(v)** Root | Privileged helper, admin prompt | Remove from App Store build | R1 |
| **2.5.1** Public APIs | Private API symbol or framework detected | Remove/replace; check third-party SDKs | R1 |
| **2.5.2** Self-contained | Downloads executable code, writes outside container | Ship code in the bundle; content-only downloads | R1 |
| **2.5.14** Recording user activity | Screen, clipboard, keystrokes, camera, mic recorded without clear consent/indicator | Explicit opt-in, visible indicator while recording, settings to stop and clear | R1 + explain UI |
| **2.5.19** Hidden features | Features gated by remote flags or hidden UI not visible to review | Make features visible or remove; describe flags in Notes | R1 / R2 |
| **3.1.1** In-App Purchase | Unlocking digital features via license keys, external payment, QR codes | Use IAP for digital content; physical goods/services may use other methods (3.1.3) | R1 / R2 |
| **3.1.2** Subscriptions | Unclear terms, missing ongoing value, period under seven days, terms/privacy links | Show price, period, renewal, links to Terms of Use and Privacy Policy near the purchase button and in metadata (read 3.1.2 for exact requirements) | R1 |
| **4.2** Minimum Functionality | Too thin, web wrapper, not "app-like" | Add native value; explain unique features in Notes | R2 then fix |
| **4.3** Spam | Similar to many apps, or several near-duplicate bundle IDs | Merge apps; show differentiation | R2 / A1 |
| **4.8** Login Services | Third-party login only | Add Sign in with Apple or another qualifying option, or explain the exception | R1 / R2 |
| **5.1.1(i)** Privacy policy | Missing/broken link in app or metadata, incomplete policy | Fix links; policy covers collection, use, third parties, retention, deletion | R1 |
| **5.1.1(ii)** Purpose strings / consent | Vague purpose string, data collected without consent | Rewrite strings; ask at point of use | R1 |
| **5.1.1(v)** Accounts | Login required without need; no in-app account deletion | Allow use without login; add deletion in app | R1 |
| **5.2.1 / 5.2.5** IP / Apple look-alike | Brand names you don't own; icon/UI looks like Finder or another Apple app | Rename, redesign, or attach authorization | R1 / R3 |
| **Binary / upload issues** | Validation fails before review | Read the email text; run the checker on the archive (signing, profile, quarantine, manifest) | - |

## How to write the reply (Apple's own advice, summarized)
From "Contact App Review" and "Appeal to the App Review Board":
- Be specific: the exact feature, guideline or step you need clarified.
- If the app was misunderstood, give the information that helps App Review understand its concept and intended functionality.
- Don't use the reply field to appeal or request an expedited review; use the Contact Us forms.
- Appeals: cite the guideline, explain point by point how the app complies, one appeal per app covering all cited guidelines. A good example in Apple's words: rejected under 2.1, "demo account and setup steps... are included in the App Review Information section... along with screenshots". A bad one: "This app is important to my business... Please take another look."
- You can request a call with an Apple representative from the reply window; include your time zone and preferred language.

## Real-world cases
See `../cases/README.md` in the repository for anonymized cases contributed by developers (each with guideline, what the reviewer said, what fixed it). Add yours.
