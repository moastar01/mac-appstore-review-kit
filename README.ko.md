<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <b>한국어</b> | <a href="README.es.md">Español</a></p>

# Mac App Store 심사 대비 키트: App Store 리젝 점검기 (Claude Code / Codex / Cursor Skill)

<p align="center"><a href="https://github.com/moastar01/mac-appstore-review-kit/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/moastar01/mac-appstore-review-kit/tests.yml?branch=main&label=CI" alt="CI status"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/moastar01/mac-appstore-review-kit" alt="License: MIT"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/releases"><img src="https://img.shields.io/github/v/release/moastar01/mac-appstore-review-kit" alt="Latest release"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/README-EN%20%7C%20%E4%B8%AD%E6%96%87%20%7C%20%E6%97%A5%E6%9C%AC%E8%AA%9E%20%7C%20%ED%95%9C%EA%B5%AD%EC%96%B4%20%7C%20ES-blue" alt="README languages: English, Chinese, Japanese, Korean, Spanish"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Claude%20Code-skill-orange" alt="Claude Code skill"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Codex%20%7C%20Cursor-supported-lightgrey" alt="Codex and Cursor supported"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python 3.8+, no dependencies"></a></p>

**제출 전에 App Store 리젝을 미리 막으세요.** AI 코딩 도구가 App Review 가이드라인(2.1, 4.3, 5.1.1, 2.4.5), Mac App Store 샌드박스와 Hardened Runtime, 공증(notarization)과 Developer ID, 개인정보 매니페스트와 ITMS-91053을 알고 점검하게 해 주는 오픈소스 Skill 및 사전 점검기입니다. macOS 우선, iOS도 지원.

<p align="center"><img src="assets/demo.gif" alt="터미널 녹화: preflight.py가 샘플 Mac 앱의 문제를 빨간 FAIL 줄과 수정 방법으로 보여 주고, 이어서 explain.py가 리젝 메일을 읽어 해당 가이드라인을 짚고 다음에 할 일을 알려 주며 답장 초안을 작성합니다" width="900"></p>
<p align="center"><sub>이 저장소의 스크립트를 합성 샘플로 실행한 실제 출력입니다(약 16초). GIF가 재생되지 않나요? <a href="assets/demo.mp4">MP4 보기</a>. 다시 녹화하려면 <code>assets/demo/record.sh</code>를 실행하세요.</sub></p>

**App Store Review Kit**는 **Claude Code, Codex, Cursor**용 오픈소스(MIT) Skill과 의존성 없는 Python 스크립트 두 개입니다. 제출 전에 Mac / iOS 앱을 **App Review 가이드라인**에 맞춰 점검하고, **App Store 리젝**을 받으면 내용을 풀어 줍니다. `preflight.py`는 `.xcarchive`, `.app`, `.ipa`, Xcode 프로젝트를 검사합니다(샌드박스와 엔타이틀먼트, 코드 서명, Hardened Runtime, Info.plist, 개인정보 매니페스트와 required-reason API, 목적 문자열, 메타데이터, 스크린샷). `explain.py`는 리젝 메일이나 ITMS 오류를 해당 가이드라인에 연결하고, 수정 방법과 App Store Connect 답장 초안을 만들어 줍니다. **Mac App Store 우선**(가이드라인 2.4.5를 깊이 있게 다룸)이며 iOS도 지원하고, 영어와 중국어로 된 규칙 181개를 담고 있습니다. 모든 것이 로컬에서 실행됩니다.

**한 줄 설치:** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`을 실행한 뒤 AI 도구에 *"제출하기 전에 내 앱을 점검해 줘"*라고 말하면 됩니다.

MIT · 제작 [moastar](https://moastar.com) ([@moastar01](https://x.com/moastar01)) · 규칙은 **2026-10-16** 버전 App Review 가이드라인을 기준으로 확인함 · Apple과 관련이 없으며 심사 통과를 보장하지 않습니다

바로가기: [만든 이유와 대상](#만든-이유와-대상) · [기능](#기능) · [빠른 시작 (30초)](#빠른-시작-30초) · [실제 출력](#실제-출력) · [잡아 주는 흔한 App Store 리젝 사유](#잡아-주는-흔한-app-store-리젝-사유) · [다른 App Store 심사 대비 Skill과 무엇이 다른가](#다른-app-store-심사-대비-skill과-무엇이-다른가) · [자주 묻는 질문](#자주-묻는-질문) · [로드맵](#로드맵)

## 만든 이유와 대상

App Store 리젝은 비슷한 원인에서 반복되는 경우가 많습니다. 샌드박스가 꺼진 헬퍼, 필요 없는 엔타이틀먼트, Mac App Store 빌드에 남아 있는 Sparkle, 모호한 목적 문자열, 개인정보 매니페스트 선언 누락, 메뉴 막대 기능을 심사자가 찾지 못한 경우 등입니다. 한 번 리젝될 때마다 며칠이 더 걸립니다. 이 키트는 AI 코딩 도구가 이런 것들을 먼저 점검하게 하고, 그래도 리젝이 오면 정확히 읽어 줍니다.

**이런 분께 맞습니다:**

- **Mac App Store**(또는 iOS)에 앱을 내는 인디 개발자·소규모 팀이고 리젝을 줄이고 싶다;
- **Claude Code, Codex, Cursor**를 쓰고 있고, AI가 추측이 아닌 실제 심사 규칙으로 일하길 원한다;
- 같은 앱을 **Developer ID(공증 후 자체 사이트 배포)와 Mac App Store** 두 곳에 내고 있어 두 빌드를 자주 헷갈린다;
- 방금 리젝 메일이나 **ITMS-xxxxx 업로드 오류**를 받아 의미와 답장 방법이 궁금하다;
- **중국 본토**에서 출시한다(ICP 번호, 중국어 간체 메타데이터, 계정 유형): `references/china-mainland.md` 참고.

**이 키트는** 심사 통과 보증도, Apple 공식 가이드라인을 대신하는 것도, Google Play 도구도 아닙니다.

## 기능

- **사전 점검기**(`preflight.py`): `.xcarchive`, `.app`, `.ipa`, 프로젝트 폴더, `Info.plist`, `.entitlements`, `PrivacyInfo.xcprivacy` 지원. 서명과 엔타이틀먼트를 Mach-O 바이너리에서 직접 읽으므로 Linux와 CI에서도 동작합니다. Mac에서는 `codesign --verify`와 quarantine 검사도 추가로 실행합니다.
- **리젝 해설**(`explain.py`): Apple의 메시지를 붙여 넣으면 해당 가이드라인, 일치 확신도, 확인 방법, 수정 방법, 영어·중국어 답장 초안을 보여 줍니다. ITMS 코드도 인식합니다.
- **구조화된 규칙 181개**(가이드라인 번호 105개, macOS 168개, iOS 166개). 각 규칙에 의미, 리젝 징후, 확인 방법, 수정 방법, Apple 링크가 있습니다(`data/rules.json`, 영어 + 중국어).
- **Mac App Store 가이드라인 2.4.5 심층 지원:** 앱과 **모든 헬퍼, 로그인 항목, XPC 서비스**의 샌드박스, 엔타이틀먼트와 임시 예외, 로그인 시 자동 실행, 라이선스 키, 업데이터, root 권한.
- **개인정보 매니페스트 검증:** required-reason API 5개 범주와 17개 이유 코드, SDK 전용 코드, 추적 도메인, 사용하지만 선언하지 않은 API, 매니페스트가 없는 framework.
- **서명과 배포:** Developer ID와 Apple Distribution 인증서, Hardened Runtime 플래그, 프로비저닝 프로파일 종류와 만료일, 공증 관련 안내.
- **메타데이터와 스크린샷:** 글자 수 제한(키워드는 UTF-8 바이트), Mac 스크린샷 크기, 알파 채널, 다른 플랫폼 언급.
- **템플릿:** Review Notes, 제출 체크리스트, `PrivacyInfo.xcprivacy`, 엔타이틀먼트, 내 앱 저장소에 넣을 수 있는 GitHub Actions 워크플로.
- **쓰던 환경 그대로:** Claude Code(`~/.claude/skills`), Codex(`~/.codex/skills`와 AGENTS.md 스니펫), Cursor(`.cursor/rules`), 공용 `~/.agents/skills`, 또는 CI에서 Python 직접 실행.
- **프라이버시 우선:** 업로드 없음, 계정 불필요, API 키 불필요, Python 3.8+ 표준 라이브러리만 사용.
- **README 6개 언어:** English, 简体中文, 繁體中文, 日本語, 한국어, Español.

## 빠른 시작 (30초)

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents 를 한 번에
# 또는: ./install.sh claude | codex | agents | cursor /path/to/app-repo | ci /path/to/app-repo
```

AI 도구에서 앱 프로젝트를 열고 다음 중 하나를 말하세요.

- "Mac App Store에 제출하기 전에 내 앱을 점검해 줘."
- "이런 리젝을 받았는데 어떻게 해야 해?" (Apple의 메시지를 붙여 넣기)
- "이번 버전의 Review Notes를 써 줘."

AI가 최신 아카이브를 찾아 점검을 실행하고, 프로젝트에서 고칠 수 있는 것은 고치고, App Store Connect에서 바꿔야 할 것을 알려 줍니다. 스크립트를 직접 실행할 수도 있습니다.

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # 가장 심각한 5개만 표시
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # 클립보드의 리젝 문구 해설
python3 $S/explain.py --rule 2.4.5         # 가이드라인의 의미 확인
```

## 작동 방식

```mermaid
flowchart LR
    A[내 앱<br/>.xcarchive / .app / 프로젝트] --> B[preflight.py<br/>빌드 점검]
    M[App Store 설명 문구<br/>및 스크린샷] --> B
    B --> C{FAIL 있음?}
    C -- 예 --> D[AI가 함께 수정<br/>각 항목에 수정 방법과 Apple 링크 제공]
    D --> B
    C -- 아니요 --> E[심사 노트와 함께 제출<br/>templates/review-notes.md]
    E --> F{App Review}
    F -- 승인 --> G[출시]
    F -- 리젝 --> H[explain.py<br/>리젝 내용 분석]
    H --> I[해당 가이드라인, 수정 단계,<br/>답장 초안 EN + 中文]
    I --> D
```

모든 작업은 사용자의 컴퓨터에서 실행됩니다. 아무것도 업로드하지 않습니다. 계정도, API 키도 필요 없으며, Python 3.8 이상(Xcode가 설치된 macOS에 기본 포함) 외에는 의존성이 없습니다.

## 실제 출력

이 저장소의 `tests/`에 있는 합성 테스트 앱과 합성 업로드 오류에 스크립트를 실행한 출력입니다(일부 발췌). `--lang zh`로 중국어 보고서도 출력할 수 있습니다.

```text
$ python3 preflight.py BadMac.app --top 8
App Store preflight  BadMac.app  [macos]

✗ FAIL CFBundleIdentifier still contains an unresolved build variable: $(PRODUCT_BUNDLE_IDENTIFIER)
         → Built bundles must contain final values. Check the build setting that should expand it.
✗ FAIL CFBundleShortVersionString '1.0 beta' is not period-separated integers
         → Use a version such as 1.2.0 (digits and periods only).
         ↗ https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring
✗ FAIL CFBundleVersion 'build-7' is not one to three period-separated integers
         → Use a build number such as 42 or 1.0.42, and increase it for every upload.
         ↗ https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion
✗ FAIL No app icon reference found (CFBundleIconName / CFBundleIconFile)
         → Add an AppIcon set to the asset catalog and select it as the target's App Icon.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.1
✗ FAIL Sparkle / custom updater detected (Info.plist SUFeedURL/SUPublicEDKey) [2.4.5(vii)]
         → Mac App Store apps must update only through the Mac App Store (2.4.5(vii)). Exclude the updater from the App Store target.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5
✗ FAIL NSCameraUsageDescription is empty or a placeholder: '' [5.1.1]
         → Write a specific sentence: what you access and how the user benefits. Empty or generic purpose strings are a common 5.1.1 rejection.
         ↗ https://developer.apple.com/documentation/bundleresources/protected-resources
✗ FAIL Signing identity looks like: Developer ID Application
         → Developer ID is for distribution outside the Mac App Store (with notarization). Export via App Store Connect / Mac App Distribution instead.
✗ FAIL App Sandbox is not enabled (com.apple.security.app-sandbox) [2.4.5(i)]
         → Mac App Store apps must be sandboxed (Guideline 2.4.5(i)). Add the App Sandbox capability.
         ↗ https://developer.apple.com/documentation/security/app-sandbox
         … 31 more findings not shown (drop --top to see all)

Result: FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
Passing does not guarantee approval; App Review also judges what no script can see.
Understand a finding: python3 explain.py --rule <guideline, e.g. 2.4.5>
```

```text
$ cat upload-error.txt
ITMS-91053: Missing API declaration - Your app's code in the "Demo Notes" file references one or
more APIs that require reasons, including the following API categories:
NSPrivacyAccessedAPICategoryUserDefaults. While no action is required at this time, starting May 1,
2024, when you upload a new app or app update, you must include a NSPrivacyAccessedAPITypes array in
your app's privacy manifest to provide approved reasons for these APIs.

$ python3 explain.py upload-error.txt --app "Demo Notes" --app-version "1.2.0 (42)"
== Rejection explained ==
Type: upload issue
Next step: Upload/processing issue: fix the build or Info.plist and upload again; no reply to App Review is needed.
Mentioned keys/codes: ITMS-91053, NSPrivacyAccessedAPICategoryUserDefaults

1. [5.1.1] Missing API declaration in privacy manifest
   Confidence: medium (inferred from wording; matched: Missing API declaration, NSPrivacyAccessedAPIType, privacy manifest, NSPrivacyAccessedAPICategory)
   What it means: If your code or SDKs use required-reason APIs (file timestamps, system boot time, disk space, active keyboards, UserDefaults), declare each category with an approved reason in PrivacyInfo.xcprivacy. Apple's article names iOS, iPadOS, tvOS, visionOS and watchOS.
   How to check: Run preflight.py; it validates categories and reason codes and finds undeclared use.
   How to fix: Add PrivacyInfo.xcprivacy to the app target (template in templates/), pick reasons that match your use, update SDKs that ship their own manifests.
   preflight.py checks: pm_missing, pm_bad_cat, pm_bad_reason, pm_sdk_reason, pm_no_reasons, pm_undeclared, pm_framework
   ↗ https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api

(the output continues with reply drafts in English and Chinese)
```

```text
$ python3 explain.py --rule 4.3
1. [4.3(a)] Spam: multiple bundle IDs of the same app
   What it means: Don't submit several apps that are essentially the same (per city, per theme); combine them using IAP or settings.
   How to check: Compare with your other apps' features and binaries.
   How to fix: Merge into one app; explain differences if they're truly distinct.
   ↗ https://developer.apple.com/app-store/review/guidelines/#4.3

2. [4.3(b)] Spam: saturated category without unique value
   What it means: Apps indistinguishable from what's already widely available (flashlight, fortune, dating, wallpapers...) are rejected unless they offer a unique, high-quality experience.
   How to check: List what's unique compared to the top 5 apps in the category.
   How to fix: Add distinctive features and describe them clearly in the reply and Review Notes.
   ↗ https://developer.apple.com/app-store/review/guidelines/#4.3
```

## 잡아 주는 흔한 App Store 리젝 사유

아래 가이드라인 번호와 ITMS 코드는 키트의 규칙 라이브러리(`data/rules.json`)에 기반합니다. 자세한 설명과 Apple 링크는 `python3 explain.py --rule <번호>` 또는 [가이드](https://moastar01.github.io/mac-appstore-review-kit/)(영어)를 보세요.

| 가이드라인 / 코드 | 의미 | 자동 점검 |
|---|---|:-:|
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 심사 중 앱이 충돌하거나 멈추거나 버그가 있었음(2.1 앱 완성도의 대표적 리젝) | — |
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 심사자가 로그인하지 못함: 데모 계정이나 데모 모드가 없음 | — |
| **[2.1(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 인앱 구입 상품을 찾을 수 없거나 버전과 함께 제출되지 않았거나 작동하지 않음 | — |
| **[2.4.5(i)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac 앱이 샌드박스 처리되지 않음(헬퍼와 로그인 항목 포함) 또는 불필요한 엔타이틀먼트 요청 | ✓ |
| **[2.4.5(iii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | 사용자 동의 없이 로그인 시 자동 실행되거나 종료 후에도 계속 실행됨 | ✓ |
| **2.4.5(vi)** | Mac App Store 빌드에 라이선스 화면, 시리얼 번호, 자체 복제 방지가 있음 | ✓ |
| **[2.4.5(vii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac App Store 빌드에 자체 업데이트 기능(Sparkle 등)이 있음 | ✓ |
| **2.5.1** | 바이너리에서 비공개 API 또는 비공개 프레임워크가 발견됨 | ✓ |
| **2.5.14** | 동의와 명확한 표시 없이 화면, 키 입력, 클립보드를 기록함 | ✓ |
| **3.1.1** | 디지털 기능 잠금 해제가 인앱 구입을 거치지 않음 | ✓ |
| **3.1.2(c)** | 구독 결제 화면에 가격, 기간, 갱신 조건, 이용약관·개인정보 처리방침 링크가 없음 | — |
| **[4.2](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)** | 최소 기능(4.2): 웹 래퍼이거나 네이티브 가치가 부족함 | — |
| **[4.3(a) / 4.3(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)** | 스팸(4.3): 거의 같은 앱·Bundle ID 여러 개, 또는 포화 카테고리에서 차별점이 없음 | — |
| **4.8** | Apple로 로그인처럼 동등한 개인정보 보호 옵션 없이 서드파티 로그인만 제공 | ✓ |
| **5.1.1(i)** | 앱 안 또는 App Store Connect의 개인정보 처리방침 링크가 없거나 열리지 않음 | ✓ |
| **[5.1.1(ii)](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | 목적 문자열이 모호하거나 비어 있음(예: NSCameraUsageDescription) | ✓ |
| **5.1.1(v)** | 계정을 만들 수 있지만 앱 안에서 계정 삭제를 할 수 없음 | ✓ |
| **5.2.5** | 아이콘이나 UI가 Finder 같은 Apple 앱과 혼동될 정도로 비슷함 | — |
| **[ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | 업로드 메일: ITMS-91053 "API 선언 누락". 코드가 required-reason API(UserDefaults, 파일 타임스탬프, 부팅 시간, 디스크 공간, 키보드)를 쓰는데 PrivacyInfo.xcprivacy에 이유가 없음 | ✓ |
| **[ITMS-91061](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | 업로드 메일: ITMS-91061 "개인정보 매니페스트 누락". 대상 서드파티 SDK가 매니페스트 없이 포함됨 | ✓ |
| **[ITMS-90683](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | 업로드 메일: ITMS-90683 "목적 문자열 누락". 권한이 필요한 API를 참조하지만 Info.plist에 UsageDescription이 없음 | ✓ |

<sub>✓ = `preflight.py`가 자동으로 점검, — = `explain.py`, 참고 문서, 체크리스트로 다룸. 실제 통과 여부는 항상 App Review가 결정합니다.</sub>

## 가이드 (웹사이트 버전)

키트의 참고 문서를 바탕으로 쓴 짧고 실용적인 페이지(영어)입니다. **[moastar01.github.io/mac-appstore-review-kit](https://moastar01.github.io/mac-appstore-review-kit/)**에서도 볼 수 있습니다.

- [Guideline 2.1 App Completeness 리젝 해결 방법](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)
- [Guideline 4.3 Spam: 중복 앱과 포화 카테고리](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)
- [Guideline 4.2 Minimum Functionality](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)
- [Guideline 5.1.1 개인정보와 목적 문자열](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)
- [개인정보 매니페스트와 ITMS-91053 Missing API declaration](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)
- [Mac App Store 샌드박스, 엔타이틀먼트, Hardened Runtime (2.4.5)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)
- [공증, Developer ID와 Mac App Store의 차이](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)
- [App Review에 답장하고 이의를 제기하는 방법](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)
- [Mac App Store 제출 체크리스트](https://moastar01.github.io/mac-appstore-review-kit/mac-app-store-submission-checklist/)
- [FAQ](https://moastar01.github.io/mac-appstore-review-kit/faq/)

## 대화 예시

> **사용자:** 메뉴 막대 앱을 Mac App Store에 제출하려고 해요. 점검해 줄 수 있나요?
> **AI:** *(가장 최근 .xcarchive를 찾아 preflight.py 실행)* 반드시 고쳐야 할 문제가 3개 있습니다. 로그인 항목 헬퍼가 샌드박스 처리되지 않았고, Sparkle이 아직 포함되어 있으며, 데스크톱 폴더 사용 목적 문구가 비어 있습니다. 엔타이틀먼트와 Info.plist는 프로젝트에서 수정했습니다. Sparkle은 App Store 타깃에서 제거해야 합니다(변경 사항은 준비해 두었습니다. 적용할까요?). 심사 담당자에게 메뉴 막대 아이콘 위치를 알려 주는 심사 노트도 여기 있습니다.

> **사용자:** *(붙여 넣기)* "Guideline 2.4.5(i) - Your app incorporates entitlements that are not needed..."
> **AI:** *(explain.py 실행)* 두 가지 엔타이틀먼트, 즉 `files.all`과 임시 예외에 관한 내용입니다. 코드 어디에서도 `files.all`이 필요하지 않아 삭제했습니다. 예외는 내보내기 기능에서 사용하므로 저장 패널과 보안 범위 북마크로 바꿨습니다. 새 빌드가 필요합니다. 아래는 답장 초안입니다. 보낼 때는 영어판을, 내용을 확인할 때는 중국어판을 사용하세요.

> **사용자:** 我是个人开发者，第一次在中国大陆上架 Mac 应用，要注意什么？
> **AI:** 个人账号在商店显示你的法定姓名；想显示品牌名得用法人实体注册组织账号。ICP 备案号要和简体中文元数据一致，关键词 100 字节（约 33 个汉字）……需要你自己确认的地方我标了「需核实」。

## 점검 항목

| 영역 | 점검 내용 |
|---|---|
| Info.plist | 필수 키, 치환되지 않은 $(VARS), 잘못된 값 타입, 버전/빌드 형식, 카테고리, 최소 OS, 아이콘, 암호화 키, Sparkle 키 |
| 사용 목적 문구 | 비어 있음 / 자리 표시자 / 너무 짧음, 잘못된 플랫폼, 활성화된 엔타이틀먼트나 사용된 API에 대한 문구 누락 |
| 엔타이틀먼트 | 앱 **및 모든 중첩된 헬퍼 / 로그인 항목 / XPC / 확장 프로그램**의 샌드박스, get-task-allow, 임시 예외, files.all, network.server, Hardened Runtime 예외, App Group 형식 |
| 서명 및 프로파일 | 서명 없음 / ad-hoc, 인증서 유형(Developer ID / 배포용 / 개발용), Hardened Runtime 플래그, 프로파일 유형과 만료일, macOS에서 codesign 검증 |
| 바이너리 | 아키텍처, SDK와 최소 OS, iOS 계열 업로드의 최소 SDK 요건, 업데이터 / 권한 상승 심볼, 손상된 실행 파일 |
| 개인정보 보호 매니페스트 | 구조, 5개 범주와 17개 사유 코드, SDK 전용 코드, 추적 도메인, 선언되지 않은 사용, 매니페스트가 없는 프레임워크 |
| 소스 코드 휴리스틱 | 비공개 프레임워크, 하드코딩된 사용자 경로, 심사 감지 플래그(2.5.19), 라이선스 키 UI, 로그인 항목, 손쉬운 사용 / 화면 기록, 서드파티 결제, 계정 삭제, 동등한 옵션이 없는 소셜 로그인, Lorem ipsum, 다른 플랫폼 언급 |
| 업로드 전 점검 | com.apple.quarantine 속성(macOS), 1024 px 아이콘, icns |
| 메타데이터 | 길이(키워드는 UTF-8 바이트 기준), 누락된 필드, URL, HTML, 가격 관련 문구, 다른 플랫폼, 중국 본토용 AI 브랜드명 |
| 스크린샷 | Mac 크기, 알파 채널, 세트당 1~10장 |

한계: 휴리스틱 점검은 틀릴 수 있습니다. 앱을 실행하거나, 디자인이나 비즈니스 모델 문제를 판단하거나, App Store Connect 설정을 볼 수는 없습니다. Linux/Windows에서는 서명을 해석만 하고 암호학적으로 검증하지는 않습니다(검증하려면 Mac에서 실행하세요).

## 다른 App Store 심사 대비 Skill과 무엇이 다른가

| | 이 키트 | [app-store-compliance](https://github.com/mjmirza/app-store-compliance) | [greenlight](https://github.com/RevylAI/greenlight) | [preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | [appstore-review-skill](https://github.com/devsemih/appstore-review-skill) |
|---|---|---|---|---|---|
| 규칙 라이브러리 | **구조화된 규칙 181개**, 가이드라인 번호 105개. 각 규칙에 의미, 리젝 징후, 확인 방법, 수정 방법, Apple 링크가 있으며 EN + 中文(JSON) | 리젝 패턴 127개 + JSON 탐지 레시피 | 코드 스캔 규칙 24개 | 가이드라인 100개 이상 색인 + 체크리스트 10개 | 규칙 문서 |
| Mac App Store 2.4.5 심층 지원(헬퍼 포함 샌드박스, 로그인 항목, 업데이터, 라이선스 키, root) | ✓ | ◐ | — | ◐ 체크리스트 | — |
| 빌드된 **macOS .app / .xcarchive** 점검 | ✓ | — | — | — | — |
| 바이너리에서 엔타이틀먼트와 서명을 읽으며, Linux/CI에서 동작 | ✓ | — | — | — | — |
| 리젝 내용 붙여 넣기 → 가이드라인 + 수정 방법 + 답장 | ✓ 스크립트, EN + 中文 | 이의 제기 플레이북 | — | — | ✓ AI 명령, EN |
| 개인정보 보호 매니페스트 사유 코드 검증 | ✓ | ? | ? | 안내 | ? |
| 키워드 **바이트** 제한, Mac 스크린샷 크기 | ✓ | ? | ? | — | ? |
| 중국 본토(계정, ICP, 허가) | ✓ | ◐ | — | ◐ | — |
| 홀드아웃 세트를 포함한 평가 스위트 | ✓ | ? | ? | — | ✓ 평가 있음 |
| 앱 저장소용 CI 템플릿 | ✓ | ✓ 훅 | ✓ | — | — |
| Google Play | — | ✓ | ✓ | — | ✓ |
| 라이선스 | MIT | ORA 2.3 | MIT | MIT | MIT |

2026-12-11에 각 프로젝트의 README와 파일 구조를 기준으로 확인했습니다. "?" = 확인하지 않음, "—" = 찾지 못함. 자세한 내용과 다른 프로젝트가 더 잘하는 점은 [docs/comparison.md](docs/comparison.md)를 참고하세요. Android도 출시한다면 Google Play 도구 중 하나를 이 키트와 함께 사용하세요.

## 커밋마다 실행하기(GitHub Actions)

```bash
./install.sh ci /path/to/your-app-repo     # copies the checker + .github/workflows/appstore-preflight.yml
```

커밋하고 푸시하세요. 푸시할 때마다 작업 요약에 보고서가 생성되며, FAIL이 있으면 실패로 표시됩니다. 시크릿이나 인증서는 필요 없습니다. 설정(프로젝트 폴더, 메타데이터 파일, 언어, strict 모드)은 워크플로 파일 상단에 있습니다.

## 테스트 및 평가

```bash
python3 -m unittest            # 34 tests
python3 tests/run_eval.py      # scores the whole kit
```

```text
appstore-review evaluation
--------------------------------------------------------
preflight scenarios                  9 / 9    100.0%
rejection matching (tuning set)     38 / 38   100.0%
rejection matching (held-out set)   12 / 12   100.0%
robustness (odd inputs, no crash)   18 / 18   100.0%
rule library                       181 rules, 105 guideline numbers, 168 macOS / 166 iOS, 47 linked to preflight checks
rule library integrity             OK
```

리젝 메시지는 이 프로젝트를 위해 App Review의 문체로 작성한 합성 텍스트이며 실제 사례가 아닙니다. 홀드아웃 세트는 튜닝이 끝난 뒤에 작성했으며, 첫 실행 결과는 11/12(91.7%)였습니다. 놓친 항목을 수정했으므로 100%라는 결과는 낙관적인 수치로 봐 주세요. 테스트 데이터는 모두 처음부터 생성했으며(아주 작은 Mach-O 파일, 가짜 프로파일) 실제 앱, 인증서, 계정 데이터는 포함하지 않습니다. `python3 tests/check_links.py`는 모든 Apple 링크를 확인합니다(네트워크 필요).

## 자주 묻는 질문

### Guideline 2.1(앱 완성도) 리젝은 어떻게 해결하나요?
2.1은 "심사자가 앱을 사용할 수 없었다"는 포괄 조항입니다. 깨끗한 Mac 또는 계정과 최신 OS에서 문제를 재현하고, 크래시 로그를 심볼리케이트하고, 자리 표시 콘텐츠를 지우고, 데모 계정이나 데모 모드를 제공하고, 심사 중 서버를 켜 두고, 인앱 구입 상품이 버전에 연결되어 있는지 확인하세요(2.1(b)). 그다음 빌드 번호를 올리고 App Store Connect에서 변경 사항을 답장한 뒤 다시 제출합니다. `python3 explain.py rejection.txt`가 답장 초안을 만들어 줍니다. 자세한 가이드(영어): [Guideline 2.1](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/).

### ITMS-91053 "Missing API declaration"이 무엇인가요?
App Store Connect 업로드 메시지입니다. 코드나 서드파티 SDK가 Apple이 정한 *required-reason API*(파일 타임스탬프, 시스템 부팅 시간, 디스크 공간, 활성 키보드, UserDefaults)를 호출하는데 `PrivacyInfo.xcprivacy`에 승인된 이유가 없을 때 나옵니다. 앱과 필요한 각 framework에 `NSPrivacyAccessedAPITypes`를 추가하고 범주와 이유 코드(내 앱만 UserDefaults를 쓴다면 `CA92.1` 등)를 적으세요. `preflight.py`는 범주와 이유 코드를 검증하고, 사용하지만 선언하지 않은 API를 알려 줍니다. Apple 문서는 iOS 계열 플랫폼을 언급하므로 macOS 전용 앱은 Apple의 최신 설명을 확인하세요. 가이드: [개인정보 매니페스트와 ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/).

### Mac 앱이 샌드박스 문제(2.4.5(i))로 리젝된 이유는?
Mac App Store 앱은 샌드박스가 필수이며, 내부의 모든 헬퍼, 로그인 항목, XPC 서비스도 포함됩니다. 흔한 원인: 헬퍼에 `com.apple.security.app-sandbox`가 없음, 쓰지 않는 엔타이틀먼트, `files.all`, 임시 예외, 설명 없는 `network.server`. 불필요한 것은 삭제하고, 사용자가 선택한 파일과 security-scoped bookmark로 바꾸고, 남는 것은 Review Notes에서 설명하세요. 가이드: [샌드박스와 Hardened Runtime](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/).

### Developer ID와 Mac App Store의 차이는? 공증이 필요한가요?
배포 경로가 두 가지입니다. **Mac App Store:** App Review를 거치고, 샌드박스 필수, Apple Distribution / Mac App Distribution 서명, 업데이트는 스토어로만, 디지털 기능 잠금 해제는 인앱 구입, 공증은 필요 없음. **Developer ID(자체 사이트 배포):** App Review 없음, 샌드박스 선택, Hardened Runtime과 공증 필수, 자체 업데이터(Sparkle 등) 사용 가능. 같은 코드베이스에서 타깃을 나눠 둘 다 내는 앱도 많습니다. 가이드: [공증, Developer ID와 Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/).

### App Review에 어떻게 답장하나요?
App Store Connect의 Resolution Center에서 답장하세요. 구체적으로, 질문에 정확히 답하고, 무엇을 바꿨고 어떻게 확인하는지 적습니다. 심사자가 오해한 경우에는 기능에 접근하는 방법을 설명하고 짧은 화면 녹화를 첨부하세요. 답장란에서 신속 심사를 요청하지 말고 Apple의 Contact Us 양식을 사용하세요. 이의 제기는 App Review Board로, 앱당 한 번입니다. 키트에는 영어·중국어 템플릿 R1(수정 완료), R2(설명), R3(정보 제공), A1(이의 제기)이 있습니다. 가이드: [App Review에 답장하기](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/).

### Guideline 4.3 Spam은 무엇이고 어떻게 대응하나요?
4.3은 거의 같은 앱이 여러 개인 경우(4.3(a))와 비슷한 앱이 넘치는 카테고리(4.3(b))를 겨냥합니다. 중복 앱은 하나로 합쳐 인앱 구입이나 설정으로 구분하고, 정말 다른 점을 답장과 Review Notes에 설명하세요. 가이드: [Guideline 4.3](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/).

### Guideline 5.1.1(개인정보)로 리젝되는 이유는?
흔한 이유: 앱 안과 App Store Connect에 개인정보 처리방침 링크가 없음, 목적 문자열이 모호하거나 비어 있음, 필요 없는 데이터 요청, 계정 생성은 되는데 앱 안 계정 삭제가 없음. 권한마다 구체적인 한 문장을 쓰고 사용하는 순간에 요청하세요. 가이드: [5.1.1 목적 문자열](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/).

### Mac App Store 빌드에서 Sparkle을 쓸 수 있나요?
아니요. 2.4.5(vii)에 따라 Mac App Store 앱은 Mac App Store를 통해서만 업데이트해야 합니다. Sparkle은 Developer ID 빌드에만 두고 App Store 타깃에서는 제외하세요. 점검기가 framework와 `SUFeedURL` 키를 알려 줍니다.

### Claude Code, Codex, Cursor에서 쓸 수 있나요?
네. `./install.sh claude`는 Claude Code Skill로, `codex`는 AGENTS.md 스니펫이 포함된 Codex Skill로, `cursor`는 내 앱 저장소에 Cursor 규칙과 Skill을, `agents`는 공용 `~/.agents/skills` 폴더를, `all`은 앞의 세 가지 사용자 수준 설치를 한 번에 합니다. 스크립트는 평범한 Python이라 다른 도구나 CI에서도 실행할 수 있습니다.

### Xcode 내부를 알아야 하나요?
아니요. AI 도구에 맡기세요. 어디를 보고 무엇을 실행할지는 Skill이 AI에게 알려 줍니다.

### 내 코드가 어딘가로 전송되나요?
아니요. 스크립트는 로컬 파일을 읽고 보고서를 출력할 뿐입니다. 계정, API 키, 네트워크 접속이 필요 없습니다.

### Linux나 Windows에서도 실행되나요?
네, Ubuntu의 GitHub Actions에서도 됩니다. 그곳에서는 서명을 파싱만 하고 암호학적으로 검증하지는 않습니다. `codesign --verify`와 quarantine 검사는 Mac에서 실행하세요.

### 점검을 통과하면 심사도 통과하나요?
아니요. App Review는 디자인, 비즈니스 모델, 동작도 판단합니다. 이 키트는 피할 수 있는 리젝을 없애 줄 뿐입니다.

### 규칙은 어디에서 오나요?
Apple의 App Review 가이드라인과 개발자 문서를 풀어 쓴 것이며, 모든 규칙에 출처 링크가 있습니다. 확인되지 않은 부분은 "needs verification"으로 표시했습니다.

## 로드맵

순서와 일정 없는 아이디어입니다. 이슈와 풀 리퀘스트를 환영합니다.

- 다른 개발자의 익명화된 실제 리젝 사례를 [cases/](cases/README.md)에 모으기.
- `references/sources.md`에 남아 있는 "needs verification" 항목을 Apple의 최신 페이지로 확인하기.
- App Store Connect 업로드(ITMS) 오류를 규칙과 점검에 더 많이 연결하기.
- visionOS, tvOS, watchOS 점검 추가.
- GitHub Actions 템플릿 외에 fastlane과 Xcode Cloud 예제 추가.

## 구성

```text
skills/appstore-review/
  SKILL.md            entry point for the AI: when to use, steps, output format
  scripts/            preflight.py (checker), explain.py (rejections, rule lookup, reply drafts)
  data/rules.json     181 rules, bilingual, machine-readable
  references/         macOS, privacy, metadata & screenshots, workflow, rejections, replies, China mainland, sources
  templates/          review notes, checklist, metadata.json, PrivacyInfo.xcprivacy, entitlements, GitHub Actions
integrations/         Cursor rule, Codex AGENTS.md snippet
assets/               animation (GIF/MP4, EN + 中文), GitHub cover image; assets/demo/ re-records them
tests/                unit tests, evaluation suite, synthetic fixtures, link checker
cases/                anonymized real-world cases (contributions welcome)
docs/comparison.md    competitor notes with sources
```

## App Store 밖에서도 배포하나요?

**Developer ID** 배포(웹사이트, Homebrew, Sparkle 업데이트)에는 자매 프로젝트 **[Mac Release Kit](https://github.com/moastar01/mac-release-kit)**을 사용하세요. codesign, Hardened Runtime, notarytool, stapler, Gatekeeper, DMG/zip, Sparkle appcast EdDSA, Homebrew cask를 오프라인으로 검사하고 공증 오류를 설명합니다. 이 키트는 App Store 제출과 심사에 집중합니다.

## 기여하기

규칙을 변경할 때는 Apple 링크가 필요합니다. 실제 리젝 경험은 [cases/](cases/README.md)에 올려 주세요. [CONTRIBUTING.md](CONTRIBUTING.md)도 참고하세요.

## 도움이 되었다면

이 키트가 리젝이나 재심사 한 번을 막아 주었다면 저장소에 ⭐를 눌러 주세요. 다른 개발자가 찾는 데 도움이 됩니다. 리젝 메일 앞에서 막막한 지인이 있다면 이 페이지를 공유해 주세요. 익명화된 실제 리젝 사례와 규칙 정정이 가장 큰 도움이 됩니다. [CONTRIBUTING.md](CONTRIBUTING.md)를 참고하세요.

## 라이선스

MIT © moastar. "App Store", "Mac App Store", "Xcode"는 Apple Inc.의 상표입니다.
