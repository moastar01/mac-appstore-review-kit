<p align="center">[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | **한국어** | [Español](README.es.md)</p>

# App Store Review Kit (macOS 우선)

<p align="center"><img src="assets/demo.gif" alt="터미널 녹화: preflight.py가 샘플 Mac 앱의 문제를 빨간 FAIL 줄과 수정 방법으로 보여 주고, 이어서 explain.py가 리젝 메일을 읽어 해당 가이드라인을 짚고 다음에 할 일을 알려 주며 답장 초안을 작성합니다" width="900"></p>
<p align="center"><sub>이 저장소의 스크립트를 합성 샘플로 실행한 실제 출력입니다(약 16초). GIF가 재생되지 않나요? <a href="assets/demo.mp4">MP4 보기</a>. 다시 녹화하려면 <code>assets/demo/record.sh</code>를 실행하세요.</sub></p>

**무엇인가요:** Claude Code, Codex, Cursor용 Skill과 작은 스크립트 두 개로, 제출하기 전에 App Review와 같은 기준으로 Mac 또는 iOS 앱을 점검합니다.
**무엇을 해 주나요:** 앱이 리젝되는 원인(샌드박스, 엔타이틀먼트, 서명, 개인정보 보호, 메타데이터)을 찾아내고, 어떤 리젝 메일이든 쉬운 말로 설명하며, 영어와 중국어로 답장을 대신 작성합니다.
**한 줄 설치:** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`을 실행한 뒤 AI 도구에 *"제출하기 전에 내 앱을 점검해 줘"*라고 말하면 됩니다.

MIT · 제작 [moastar](https://moastar.com) ([@moastar01](https://x.com/moastar01)) · 규칙은 **2026-10-16** 버전 App Review 가이드라인을 기준으로 확인함 · Apple과 관련이 없으며 심사 통과를 보장하지 않습니다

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

## 빠른 시작

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents in one go
# or: ./install.sh claude | codex | agents | cursor /path/to/app-repo | ci /path/to/app-repo
```

그런 다음 AI 도구에서 앱 프로젝트를 열고 다음 중 하나를 말해 보세요.

- "Mac App Store에 제출하기 전에 내 앱을 점검해 줘."
- "리젝됐는데 어떻게 해야 해?" *(Apple의 메시지를 붙여 넣기)*
- "이번 버전의 심사 노트(Review Notes)를 작성해 줘."

AI는 가장 최근 아카이브를 찾아 점검을 실행하고, 프로젝트에서 고칠 수 있는 부분을 수정하며, App Store Connect에서 무엇을 바꿔야 하는지 알려 줍니다.

스크립트를 직접 실행할 수도 있습니다.

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # only the 5 worst findings
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # explain the rejection text on your clipboard
python3 $S/explain.py --rule 2.4.5         # what does a guideline mean?
```

## 실제 출력

`tests/`의 합성 테스트 앱에서 나온 결과입니다(일부 생략).

```text
$ python3 preflight.py BadMac.app
App Store preflight  BadMac.app  [macos]

✗ FAIL CFBundleIdentifier still contains an unresolved build variable: $(PRODUCT_BUNDLE_IDENTIFIER)
         → Built bundles must contain final values. Check the build setting that should expand it.
✗ FAIL Sparkle / custom updater detected (Info.plist SUFeedURL/SUPublicEDKey) [2.4.5(vii)]
         → Mac App Store apps must update only through the Mac App Store (2.4.5(vii)). Exclude the updater from the App Store target.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5
✗ FAIL Signing identity looks like: Developer ID Application
         → Developer ID is for distribution outside the Mac App Store (with notarization). Export via App Store Connect / Mac App Distribution instead.
✗ FAIL App Sandbox is not enabled (com.apple.security.app-sandbox) [2.4.5(i)]
         → Mac App Store apps must be sandboxed (Guideline 2.4.5(i)). Add the App Sandbox capability.
         ↗ https://developer.apple.com/documentation/security/app-sandbox
✗ FAIL Nested executable Library/LoginItems/BadHelper.app is not sandboxed [2.4.5(i)]
✗ FAIL Reason E174.1 is not valid for NSPrivacyAccessedAPICategoryUserDefaults
         → Valid codes: 1C8F.1, AC6B.1, C56D.1, CA92.1.
...
Result: FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
```

```text
$ python3 explain.py rejection.txt --app "Demo Notes" --app-version "1.2.0 (42)"
== Rejection explained ==
Type: binary rejection
Next step: Binary rejection: fix the app, upload a NEW build with a higher build number, reply in App Store Connect, then resubmit.

1. [2.4.5(vii)] Own update mechanism (Sparkle etc.)
   Confidence: high (message names Guideline 2.4.5(vii); matched: update, Sparkle, check for updates, update mechanism)
   What it means: Mac App Store apps must be updated only through the Mac App Store; Sparkle or any custom updater, update prompts or download links are not allowed.
   How to check: Look for Sparkle.framework, SUFeedURL, 'Check for Updates' menu items or download links.
   How to fix: Exclude the updater from the App Store target (separate target or build flag) and remove the menu item and Info.plist keys.
   ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5

== Reply draft (English) ==
Hello App Review Team,

Thank you for reviewing Demo Notes. We have addressed the issues in 1.2.0 (42):

Guideline 2.4.5(vii) - Own update mechanism (Sparkle etc.)
- Change: <what you changed and where - write what you actually did>
- How to verify: <steps: open X > click Y>
...
== Reply draft (Chinese) ==
...
```

## 이 키트를 선택하는 이유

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

- **Xcode 내부 구조를 알아야 하나요?** 아니요. AI 도구에 요청하세요. 어디를 보고 무엇을 실행해야 하는지는 Skill이 AI에게 알려 줍니다.
- **제 코드가 어딘가로 전송되나요?** 아니요. 스크립트는 로컬 파일만 읽고 보고서를 출력합니다.
- **점검을 통과하면 심사도 통과하나요?** 아니요. App Review는 디자인, 비즈니스 모델, 동작도 판단합니다. 이 키트는 피할 수 있는 리젝을 없애 줍니다.
- **규칙은 어디서 왔나요?** Apple의 App Review 가이드라인과 개발자 문서를 풀어 쓴 것이며, 모든 규칙에 출처 링크가 있습니다. 확인되지 않은 내용은 "needs verification"으로 표시되어 있습니다.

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

## 기여하기

**메인테이너 안내:** 저장소를 공유할 때 커버 이미지가 표시되게 하려면 GitHub에서 저장소를 열고 → *Settings* → *General* → *Social preview* → *Edit* → *Upload an image…*로 이동해 `assets/social-preview.png`(1280×640)를 선택하세요.

규칙을 변경할 때는 Apple 링크가 필요합니다. 실제 리젝 경험은 [cases/](cases/README.md)에 올려 주세요. [CONTRIBUTING.md](CONTRIBUTING.md)도 참고하세요.

## 라이선스

MIT © moastar. "App Store", "Mac App Store", "Xcode"는 Apple Inc.의 상표입니다.
