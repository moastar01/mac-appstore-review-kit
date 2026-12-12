<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <b>繁體中文</b> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a></p>

# Mac App Store 上架審核工具包：App Store 審核被拒檢查器，Claude Code / Codex / Cursor 通用 Skill

<p align="center"><a href="https://github.com/moastar01/mac-appstore-review-kit/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/moastar01/mac-appstore-review-kit/tests.yml?branch=main&label=CI" alt="CI status"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/moastar01/mac-appstore-review-kit" alt="License: MIT"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/releases"><img src="https://img.shields.io/github/v/release/moastar01/mac-appstore-review-kit" alt="Latest release"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/README-EN%20%7C%20%E4%B8%AD%E6%96%87%20%7C%20%E6%97%A5%E6%9C%AC%E8%AA%9E%20%7C%20%ED%95%9C%EA%B5%AD%EC%96%B4%20%7C%20ES-blue" alt="README languages: English, Chinese, Japanese, Korean, Spanish"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Claude%20Code-skill-orange" alt="Claude Code skill"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Codex%20%7C%20Cursor-supported-lightgrey" alt="Codex and Cursor supported"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python 3.8+, no dependencies"></a></p>

**提交前先查一遍，避開 App Store 審核被拒。** 開源的上架避坑 Skill + 預檢指令碼，讓 AI 程式設計工具按《App 審核指南》（2.1、4.3、5.1.1、2.4.5）幫你檢查：Mac 沙盒與 Hardened Runtime、公證與 Developer ID、隱私清單與 ITMS-91053。Mac 上架優先，也支援 iOS。

<p align="center"><img src="assets/demo.zh-CN.gif" alt="終端機錄影：preflight.py 以紅色 FAIL 列出範例 Mac App 的問題並附上修正方式；接著 explain.py 讀取一封退件信，指出對應的審核條款、說明下一步該做什麼，並擬好回覆草稿" width="900"></p>
<p align="center"><sub>全部都是本儲存庫的腳本在合成範例上的真實輸出，約 16 秒。GIF 無法播放？<a href="assets/demo.zh-CN.mp4">觀看 MP4</a>。重新錄製：<code>assets/demo/record.sh</code>。</sub></p>

**App Store 上架審核工具包**是一個開源（MIT）的 **Claude Code、Codex、Cursor** Skill，外加兩個零依賴的 Python 指令碼：提交前按《App 審核指南》檢查你的 Mac / iOS App，被拒後再幫你**讀懂 App Store 審核被拒郵件**。`preflight.py` 能檢查 `.xcarchive`、`.app`、`.ipa` 或 Xcode 工程（沙盒與許可權、程式碼簽名、Hardened Runtime、Info.plist、隱私清單與必須宣告理由的 API、許可權用途說明、商店文案、截圖）；`explain.py` 把被拒郵件或 ITMS 上傳錯誤對應到具體條款，給出修改辦法，並寫好回覆 App Store Connect 的草稿。**Mac 上架優先**（深入覆蓋 2.4.5），同時支援 iOS，內建 181 條中英雙語規則，全部在本地執行。

**一行安裝：** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`，然後對 AI 說一句「幫我檢查這個 App 能不能過審」。

MIT 開源 · 作者 [moastar](https://moastar.com)（[@moastar01](https://x.com/moastar01)）· 規則對照 **2026-10-16** 版《App 審核指南》· 與 Apple 無關，不保證一定過審

快速跳轉: [為什麼做這個，適合誰用](#為什麼做這個適合誰用) · [功能一覽](#功能一覽) · [30 秒快速上手](#30-秒快速上手) · [真實輸出](#真實輸出) · [它能幫你查出的常見 App Store 審核被拒原因](#它能幫你查出的常見-app-store-審核被拒原因) · [和同類上架審核 Skill 有什麼不同](#和同類上架審核-skill-有什麼不同) · [常見問題](#常見問題) · [路線圖](#路線圖)

## 為什麼做這個，適合誰用

很多 App Store 審核被拒都出在同一小撮原因上：輔助程序沒開沙盒、多申請了不需要的許可權、Mac App Store 版本里忘了去掉 Sparkle 更新器、許可權用途說明寫得太籠統、隱私清單漏宣告、審核員找不到選單欄裡的功能。每被拒一次就要多等幾天。這個工具包讓 AI 程式設計工具先替你把這些坑查一遍，萬一還是被拒，也能讀懂被拒原因。

**適合你，如果你：**

- 是個人開發者或小團隊，要做 **Mac 上架**（或 iOS 上架），想少被拒幾次；
- 在用 **Claude Code、Codex 或 Cursor**，希望 AI 按真實的審核規則辦事，而不是憑感覺；
- 同一個 App 既發 **Developer ID（公證後自己官網分發）又上 Mac App Store**，總是搞混兩個包；
- 剛收到被拒郵件，或看到 **ITMS-xxxxx 上傳報錯**，想知道什麼意思、怎麼回覆；
- 從**中國大陸**上架（ICP 備案號、簡體中文後設資料、賬號型別）：見 `references/china-mainland.md`。

**它不是**過審保證，不能代替你閱讀 Apple 官方指南，也不是 Google Play 工具。

## 功能一覽

- **上架預檢指令碼**（`preflight.py`）：支援 `.xcarchive`、`.app`、`.ipa`、工程資料夾、`Info.plist`、`.entitlements`、`PrivacyInfo.xcprivacy`。直接從 Mach-O 二進位制讀取簽名和許可權，所以在 Linux 和 CI 上也能跑；在 Mac 上還會加做 `codesign --verify` 和 quarantine 檢查。
- **被拒郵件解讀**（`explain.py`）：貼上 Apple 的原文，得到對應條款、匹配把握、檢查方法、修改辦法，以及中英文回覆草稿，能識別 ITMS 程式碼。
- **181 條結構化規則**，覆蓋 105 個條款編號，168 條適用 macOS、166 條適用 iOS，每條都有含義、被拒跡象、檢查方法、修改辦法和 Apple 官方連結（`data/rules.json`，中英雙語）。
- **深入 Mac App Store 2.4.5：** App 以及**每個輔助程序、登入項、XPC 服務**的沙盒、許可權與臨時例外、開機自啟、License 序列號、更新器、root 提權。
- **隱私清單校驗：** 5 個必須宣告理由的 API 類別和 17 個理由程式碼、僅限 SDK 的程式碼、跟蹤域名、用了但沒宣告的 API、缺少隱私清單的 framework。
- **簽名與分發：** Developer ID 與 Apple Distribution 證書、Hardened Runtime 標誌、描述檔案型別與有效期、公證說明。
- **商店文案與截圖：** 欄位長度（關鍵詞按 UTF-8 位元組數算）、Mac 截圖尺寸、透明通道、是否提到其他平臺。
- **模板：** 審核備註（Review Notes）、提交清單、`PrivacyInfo.xcprivacy`、許可權檔案、可放進你自己 App 倉庫的 GitHub Actions 工作流。
- **在你常用的工具裡就能用：** Claude Code（`~/.claude/skills`）、Codex（`~/.codex/skills` 加 AGENTS.md 片段）、Cursor（`.cursor/rules`）、通用的 `~/.agents/skills`，或者在 CI 裡直接跑 Python。
- **完全本地：** 不上傳、不註冊、不要 API Key，只用 Python 3.8+ 標準庫。
- **README 有 6 種語言：** English、簡體中文、繁體中文、日本語、한국어、Español。

## 30 秒快速上手

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # 一次裝好 Claude Code + Codex + ~/.agents
# 或者：./install.sh claude | codex | agents | cursor /你的App倉庫 | ci /你的App倉庫
```

在 AI 工具裡開啟你的 App 工程，說下面任意一句：

- 「我要提交 Mac App Store 了，幫我檢查一下。」
- 「我被拒了，該怎麼辦？」（把 Apple 的郵件原文貼進去）
- 「幫我寫這個版本的審核備註。」

AI 會找到最新的歸檔、跑檢查、能改的直接在你的工程裡改，並告訴你 App Store Connect 裡要改什麼。你也可以自己跑指令碼：

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive --lang zh
python3 $S/preflight.py path/to/MyAppProject --lang zh
python3 $S/preflight.py MyApp.app --top 5   # 只看最嚴重的 5 條
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py - --lang zh # 解讀剪貼簿裡的被拒郵件
python3 $S/explain.py --rule 2.4.5          # 這個條款到底什麼意思？
```

## 運作方式

```mermaid
flowchart LR
    A[你的 App<br/>.xcarchive / .app / 專案] --> B[preflight.py<br/>檢查建置結果]
    M[App Store 說明文字<br/>與截圖] --> B
    B --> C{有 FAIL 嗎？}
    C -- 有 --> D[AI 和你一起修正<br/>每項發現都附修正方式和 Apple 連結]
    D --> B
    C -- 沒有 --> E[附上審核備註送審<br/>templates/review-notes.md]
    E --> F{App Review}
    F -- 通過 --> G[上架]
    F -- 退件 --> H[explain.py<br/>解讀退件內容]
    H --> I[對應條款、修正步驟、<br/>回覆草稿 EN + 中文]
    I --> D
```

所有作業都在你的電腦上執行，不會上傳任何東西。不需要帳號、不需要 API 金鑰，除了 Python 3.8 以上（安裝 Xcode 的 macOS 已內建）之外沒有其他相依套件。

## 真實輸出

以下是在本儲存庫 `tests/` 的合成測試 App 與一則合成上傳錯誤上實際執行腳本的輸出（已節錄，英文版；加上 `--lang zh` 可輸出簡體中文報告）：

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

## 它能幫你查出的常見 App Store 審核被拒原因

下表的條款編號和 ITMS 程式碼都來自工具包的規則庫（`data/rules.json`）。每條的詳細說明和 Apple 連結：`python3 explain.py --rule <編號>`，或看[上架避坑指南](https://moastar01.github.io/mac-appstore-review-kit/)。

| 條款 / 程式碼 | 是什麼問題 | 自動檢查 |
|---|---|:-:|
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 審核時 App 閃退、卡死或有明顯 bug（最典型的 2.1 App 完整性被拒） | — |
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 審核員登入不了：沒有提供演示賬號或演示模式 | — |
| **[2.1(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 內購商品找不到、沒隨版本提交，或購買不可用 | — |
| **[2.4.5(i)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac App 沒開沙盒（包括輔助程序、登入項），或申請了用不到的許可權 | ✓ |
| **[2.4.5(iii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | 未經使用者同意就開機自啟，或退出後程序還在後臺執行 | ✓ |
| **2.4.5(vi)** | Mac App Store 版本里帶有 License 介面、序列號或自制的防盜版機制 | ✓ |
| **[2.4.5(vii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac App Store 版本里自帶更新機制（Sparkle 等） | ✓ |
| **2.5.1** | 二進位制裡發現非公開 API 或私有 framework | ✓ |
| **2.5.14** | 未經同意、也沒有明顯提示就錄製螢幕、鍵盤輸入或剪貼簿 | ✓ |
| **3.1.1** | 數字功能的解鎖沒有走 App 內購買（IAP） | ✓ |
| **3.1.2(c)** | 訂閱付費頁缺少價格、週期、續訂說明，或缺少使用條款 / 隱私政策連結 | — |
| **[4.2](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)** | 最低功能要求：只是網頁套殼，或原生價值太少（4.2） | — |
| **[4.3(a) / 4.3(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)** | 4.3 垃圾應用 / 重複應用：多個幾乎一樣的 App 或 Bundle ID，或在飽和品類裡沒有獨特價值 | — |
| **4.8** | 有第三方登入卻沒有同等的隱私友好選項（如透過 Apple 登入） | ✓ |
| **5.1.1(i)** | App 內或 App Store Connect 裡隱私政策連結缺失或打不開 | ✓ |
| **[5.1.1(ii)](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | 許可權用途說明太籠統或為空（例如 NSCameraUsageDescription） | ✓ |
| **5.1.1(v)** | 支援註冊賬號卻沒有在 App 內提供刪除賬號 | ✓ |
| **5.2.5** | 圖示或介面和蘋果自家 App（如訪達）過於相似 | — |
| **[ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | 上傳郵件：ITMS-91053「缺少 API 宣告」。程式碼用到了必須宣告理由的 API（UserDefaults、檔案時間戳、開機時間、磁碟空間、鍵盤），PrivacyInfo.xcprivacy 裡沒寫理由 | ✓ |
| **[ITMS-91061](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | 上傳郵件：ITMS-91061「缺少隱私清單」。清單名單裡的第三方 SDK 沒帶隱私清單 | ✓ |
| **[ITMS-90683](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | 上傳郵件：ITMS-90683「缺少許可權用途說明」。引用了需要授權的 API，但 Info.plist 裡沒有對應的 UsageDescription | ✓ |

<sub>✓ = `preflight.py` 會自動檢查；— = 由 `explain.py`、參考文件和清單覆蓋。具體能否透過，始終以 App Review 的判斷為準。</sub>

## 上架避坑指南（網站版）

根據工具包參考文件寫成的簡短實用頁面（英文），同步釋出在 **[moastar01.github.io/mac-appstore-review-kit](https://moastar01.github.io/mac-appstore-review-kit/)**：

- [Guideline 2.1 App Completeness：App 完整性被拒怎麼辦](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)
- [Guideline 4.3 Spam：重複應用 / 垃圾應用被拒](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)
- [Guideline 4.2 最低功能要求](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)
- [Guideline 5.1.1 隱私與許可權用途說明](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)
- [隱私清單與 ITMS-91053 缺少 API 宣告](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)
- [Mac App Store 沙盒、許可權與 Hardened Runtime（2.4.5）](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)
- [公證、Developer ID 與 Mac App Store 的區別](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)
- [怎麼回覆 App Review、怎麼申訴](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)
- [Mac App Store 上架提交清單](https://moastar01.github.io/mac-appstore-review-kit/mac-app-store-submission-checklist/)
- [常見問題](https://moastar01.github.io/mac-appstore-review-kit/faq/)

## 對話範例

> **你：** 我準備把選單列 App 送上 Mac App Store，可以幫我檢查嗎？
> **AI：** *（找到最新的 .xcarchive，執行 preflight.py）* 有 3 個必須修正的問題：登入項目的 helper 沒有啟用沙盒、Sparkle 仍包含在內、桌面資料夾的用途說明是空的。我已經在專案中修正了權限和 Info.plist；你還需要把 Sparkle 從 App Store 的 target 中移除（我已經準備好這項修改，要我套用嗎？）。這裡附上審核備註，告訴審核人員選單列圖示在哪裡。

> **你：** *（貼上）* "Guideline 2.4.5(i) - Your app incorporates entitlements that are not needed..."
> **AI：** *（執行 explain.py）* 這是關於兩個權限：`files.all` 和一個暫時性例外。你的程式碼沒有任何地方需要 `files.all`，所以我已經移除它。那個例外是匯出功能在使用，所以我改成「儲存面板 + 安全性範圍書籤」。這次需要上傳新的建置版本。以下是回覆草稿：英文版用來送出，中文版讓你核對內容。

> **你：** 我是个人开发者，第一次在中国大陆上架 Mac 应用，要注意什么？
> **AI：** 个人账号在商店显示你的法定姓名；想显示品牌名得用法人实体注册组织账号。ICP 备案号要和简体中文元数据一致，关键词 100 字节（约 33 个汉字）……需要你自己确认的地方我标了「需核实」。

## 檢查哪些項目

| 範圍 | 檢查內容 |
|---|---|
| Info.plist | 必填鍵值、未展開的 $(VARS)、值的型別錯誤、版本/建置編號格式、類別、最低系統版本、圖示、加密聲明鍵值、Sparkle 鍵值 |
| 用途說明 | 空白 / 佔位文字 / 太短、平台不符、已啟用權限或使用相關 API 卻沒有撰寫說明 |
| 權限（entitlements） | App 本身**以及每個內嵌的 helper / 登入項目 / XPC / 延伸功能**的沙盒、get-task-allow、暫時性例外、files.all、network.server、Hardened Runtime 例外、App Group 格式 |
| 簽章與描述檔 | 未簽章 / ad-hoc、憑證類型（Developer ID / 發佈 / 開發）、Hardened Runtime 旗標、描述檔類型與到期日、在 macOS 上以 codesign 驗證 |
| 二進位檔 | 架構、SDK 與最低系統版本、iOS 系列上傳的 SDK 最低要求、更新程式 / 權限提升的符號、損毀的執行檔 |
| 隱私權資訊清單 | 結構、全部 5 個類別與 17 個理由代碼、僅限 SDK 的代碼、追蹤網域、使用了卻未宣告、沒有清單的 framework |
| 原始碼啟發式檢查 | 私有 framework、寫死的使用者路徑、審核偵測旗標（2.5.19）、授權金鑰介面、登入項目、輔助使用 / 螢幕錄製、第三方付款、刪除帳號、第三方登入缺少同等選項、Lorem ipsum、提及其他平台 |
| 上傳前檢查 | com.apple.quarantine 屬性（macOS）、1024 px 圖示、icns |
| 中繼資料 | 長度（關鍵字以 UTF-8 位元組計算）、缺少欄位、網址、HTML、價格用語、其他平台、面向中國大陸的 AI 品牌名稱 |
| 截圖 | Mac 尺寸、alpha 色版、每組 1–10 張 |

限制：啟發式檢查可能出錯；它無法執行你的 App、判斷設計或商業模式問題，也看不到 App Store Connect 的設定。在 Linux/Windows 上只會解析簽章，不會進行密碼學驗證（需要驗證時請在 Mac 上執行）。

## 和同類上架審核 Skill 有什麼不同

| | 本工具包 | [app-store-compliance](https://github.com/mjmirza/app-store-compliance) | [greenlight](https://github.com/RevylAI/greenlight) | [preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | [appstore-review-skill](https://github.com/devsemih/appstore-review-skill) |
|---|---|---|---|---|---|
| 規則庫 | **181 條結構化規則**，涵蓋 105 個條款編號，每條都有含義、退件跡象、如何檢查、如何修正、Apple 連結，英文 + 中文（JSON） | 127 種退件模式 + JSON 偵測配方 | 24 條程式碼掃描規則 | 100 多條條款索引 + 10 份檢查清單 | 規則文件 |
| 深入涵蓋 Mac App Store 2.4.5（含 helper 的沙盒、登入項目、更新程式、授權金鑰、root） | ✓ | ◐ | — | ◐ 檢查清單 | — |
| 檢查已建置的 **macOS .app / .xcarchive** | ✓ | — | — | — | — |
| 直接從二進位檔讀取權限與簽章，可在 Linux/CI 上執行 | ✓ | — | — | — | — |
| 貼上退件內容 → 條款 + 修正方式 + 回覆 | ✓ 腳本，英文 + 中文 | 申訴手冊 | — | — | ✓ AI 指令，英文 |
| 隱私權資訊清單理由代碼驗證 | ✓ | ? | ? | 指引 | ? |
| 關鍵字**位元組**上限、Mac 截圖尺寸 | ✓ | ? | ? | — | ? |
| 中國大陸（帳號、ICP、許可證） | ✓ | ◐ | — | ◐ | — |
| 含保留測試集的評估套件 | ✓ | ? | ? | — | ✓ 有評估 |
| 給你的 App 儲存庫使用的 CI 範本 | ✓ | ✓ hooks | ✓ | — | — |
| Google Play | — | ✓ | ✓ | — | ✓ |
| 授權 | MIT | ORA 2.3 | MIT | MIT | MIT |

2026-12-11 根據各專案的 README 與檔案結構核對；「?」= 未核對，「—」= 未找到。詳細內容以及其他專案做得更好的地方，請見 [docs/comparison.md](docs/comparison.md)。如果你也要上架 Android，可以搭配其中一個支援 Google Play 的工具一起使用。

## 每次提交都自動檢查（GitHub Actions）

```bash
./install.sh ci /path/to/your-app-repo     # copies the checker + .github/workflows/appstore-preflight.yml
```

提交並推送即可。每次推送都會在工作摘要中產生報告，只要有 FAIL 就會標示失敗。不需要任何密鑰或憑證。設定（專案資料夾、中繼資料檔案、語言、嚴格模式）位於工作流程檔案的頂端。

## 測試與評估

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

退件訊息都是為本專案依照 App Review 的行文風格撰寫的合成文字，並非真實案例。保留測試集是在調整完成之後才撰寫的：第一次執行得到 11/12（91.7%），漏掉的那一項後來已修正，因此 100% 應視為偏樂觀的結果。測試資料全部從零產生（極小的 Mach-O 檔案、假的描述檔），不含任何真實的 App、憑證或帳號資料。`python3 tests/check_links.py` 會檢查所有 Apple 連結（需要網路）。

## 常見問題

### 2.1 App 完整性（App Completeness）被拒怎麼辦？
2.1 是「審核員沒法正常使用你的 App」的兜底條款。在乾淨的 Mac 或賬號、最新系統上覆現問題，符號化崩潰日誌，去掉佔位內容，給審核員提供演示賬號或演示模式，審核期間保持伺服器可用，並確認內購商品已隨版本提交（2.1(b)）。然後提高構建號，在 App Store Connect 裡回覆你改了什麼，再重新提交。`python3 explain.py rejection.txt --lang zh` 可以幫你起草回覆。詳細指南（英文）：[Guideline 2.1](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)。

### ITMS-91053「缺少 API 宣告」是什麼意思？
這是 App Store Connect 的上傳提示：你的程式碼或第三方 SDK 呼叫了 Apple 要求「必須宣告理由」的 API（檔案時間戳、開機時間、磁碟空間、活動鍵盤、UserDefaults），但 `PrivacyInfo.xcprivacy`（隱私清單）裡沒有給出獲批的理由。在 App 以及每個需要的 framework 里加上 `NSPrivacyAccessedAPITypes`，寫明類別和理由程式碼（例如只有自己 App 用 UserDefaults 就填 `CA92.1`）。`preflight.py` 會校驗類別和理由程式碼，並提示你用了但沒宣告的 API。Apple 文章明確列出的是 iOS 系平臺；純 macOS App 的執行範圍請以 Apple 當前說明為準。指南：[隱私清單與 ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)。

### Mac App 因為沙盒被拒（2.4.5(i)）怎麼辦？
Mac App Store 的 App 必須開啟沙盒，包括 App 內每一個輔助程序、登入項和 XPC 服務。常見原因：輔助程序沒有 `com.apple.security.app-sandbox`、申請了用不到的許可權、`files.all`、臨時例外（temporary exception）、用了 `network.server` 卻沒說明。把用不到的刪掉，改用「使用者選擇的檔案 + security-scoped bookmark」，剩下的在審核備註裡解釋清楚。指南：[沙盒與 Hardened Runtime](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)。

### Developer ID 和 Mac App Store 有什麼區別？要不要公證？
這是兩條不同的分發渠道。**Mac App Store：** 要過 App Review、必須開沙盒、用 Apple Distribution / Mac App Distribution 簽名、只能透過商店更新、數字功能解鎖要用內購；不需要公證。**Developer ID（自己官網分發）：** 不經 App Review、沙盒可選、必須開 Hardened Runtime 並做公證（notarization）、可以用自己的更新器（比如 Sparkle）。很多 App 同一份程式碼、用不同 target 同時發兩個渠道。指南：[公證、Developer ID 與 Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)。

### 怎麼回覆 App Review？怎麼申訴？
在 App Store Connect 的 Resolution Center 裡回覆，寫具體，問什麼答什麼，說清楚改了什麼、怎麼驗證。如果是審核員誤解了，就寫明功能入口，並附一段簡短的錄屏。不要在回覆裡要求加急審核，加急要走 Apple 的 Contact Us 表單。申訴提交給 App Review Board，每個 App 一次。工具包裡有中英文模板：R1（已修復）、R2（澄清）、R3（補充資訊）、A1（申訴）。指南：[怎麼回覆 App Review](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)。

### 4.3 垃圾應用 / 重複應用被拒是什麼意思？怎麼回應？
4.3 針對的是幾個幾乎一樣的 App（4.3(a)），以及滿是同質化 App 的品類（4.3(b)）。把重複的 App 合併成一個，用內購或設定區分；在回覆和審核備註裡說清楚真正不同的地方。指南：[Guideline 4.3](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)。

### 5.1.1 隱私條款被拒是為什麼？
常見原因：App 內和 App Store Connect 裡沒有隱私政策連結、許可權用途說明太籠統或為空、申請了用不到的資料、支援註冊賬號卻沒有 App 內刪除賬號。每個許可權寫一句具體的話，並在用到的那一刻再申請。指南：[5.1.1 許可權用途說明](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)。

### Mac App Store 版本能用 Sparkle 嗎？
不能。2.4.5(vii) 規定 Mac App Store 的 App 只能透過 Mac App Store 更新。Sparkle 留在 Developer ID 版本里，App Store 的 target 裡去掉；檢查器會標出 framework 和 `SUFeedURL`。

### 支援 Claude Code、Codex 和 Cursor 嗎？
支援。`./install.sh claude` 裝成 Claude Code Skill，`codex` 裝成 Codex Skill 並給出 AGENTS.md 片段，`cursor` 往你的 App 倉庫里加 Cursor 規則和 Skill，`agents` 用通用的 `~/.agents/skills` 目錄，`all` 一次裝好前三個使用者級安裝。指令碼就是普通 Python，別的工具或你的 CI 也能直接跑。

### 我需要懂 Xcode 的內部細節嗎？
不需要。直接跟 AI 說就行，Skill 會告訴 AI 去哪裡看、跑什麼。

### 我的程式碼會被上傳嗎？
不會。指令碼只讀取本地檔案並列印報告。不用註冊、不用 API Key、不聯網。

### 能在 Linux 或 Windows 上執行嗎？
可以，包括 Ubuntu 上的 GitHub Actions。這些系統上只解析簽名結構，不做密碼學校驗；要做 `codesign --verify` 和 quarantine 檢查，請在 Mac 上執行。

### 檢查透過就一定過審嗎？
不一定。App Review 還會評判設計、商業模式和實際行為。工具包只負責消除可以避免的被拒。

### 規則從哪來的？
來自 Apple《App 審核指南》和開發者文件，用自己的話轉述，每條規則都附出處連結。沒核實的地方標註「需核實」。

## 路線圖

下面是一些想法，不分先後，也沒有時間表，歡迎提 issue 和 PR。

- 收集其他開發者匿名的真實被拒案例，放進 [cases/](cases/README.md)。
- 對照 Apple 當前頁面，核實 `references/sources.md` 裡剩下的「需核實」項。
- 把更多 App Store Connect 上傳（ITMS）報錯對應到規則和檢查。
- 增加 visionOS、tvOS、watchOS 的檢查。
- 在 GitHub Actions 模板之外，補充 fastlane 和 Xcode Cloud 的示例。

## 內容一覽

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

## 也要在 App Store 之外發佈？

**Developer ID** 分發（官網下載、Homebrew、Sparkle 自動更新）請用姊妹專案 **[Mac Release Kit](https://github.com/moastar01/mac-release-kit)**：離線檢查 codesign、Hardened Runtime、notarytool 公證、stapler 裝訂、Gatekeeper、DMG/zip、Sparkle appcast EdDSA 簽名和 Homebrew cask，並以中英文解讀公證錯誤。本工具專注於 App Store 提交與審核。

## 參與貢獻

修改規則時需要附上 Apple 連結。真實的退件經驗歡迎放到 [cases/](cases/README.md)。詳見 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 如果它幫到了你

如果這個工具包幫你少被拒了一次、少等了幾天，給倉庫點個 ⭐，能讓更多開發者找到它。身邊有人正被審核被拒的郵件難住？把這個頁面發給他。最有價值的貢獻是匿名的真實被拒案例和規則勘誤，見 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 授權

MIT © moastar。"App Store"、"Mac App Store"、"Xcode" 是 Apple Inc. 的商標。
