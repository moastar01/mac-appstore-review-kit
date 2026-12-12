<p align="center">[English](README.md) | [简体中文](README.zh-CN.md) | **繁體中文** | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)</p>

# App Store 上架審核工具包（macOS 優先）

<p align="center"><img src="assets/demo.zh-CN.gif" alt="終端機錄影：preflight.py 以紅色 FAIL 列出範例 Mac App 的問題並附上修正方式；接著 explain.py 讀取一封退件信，指出對應的審核條款、說明下一步該做什麼，並擬好回覆草稿" width="900"></p>
<p align="center"><sub>全部都是本儲存庫的腳本在合成範例上的真實輸出，約 16 秒。GIF 無法播放？<a href="assets/demo.zh-CN.mp4">觀看 MP4</a>。重新錄製：<code>assets/demo/record.sh</code>。</sub></p>

**這是什麼：** 一個給 Claude Code、Codex 和 Cursor 使用的 Skill，外加兩個小腳本，在你送審之前，用 App Review 的標準先檢查你的 Mac 或 iOS App。
**能為你做什麼：** 找出導致 App 被退件的問題（沙盒、權限、簽章、隱私、中繼資料），用白話解釋任何退件信，並替你寫好英文和中文的回覆。
**一行安裝：** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`，然後對你的 AI 工具說*「送審前幫我檢查這個 App」*。

MIT · 作者 [moastar](https://moastar.com)（[@moastar01](https://x.com/moastar01)）· 規則已對照 **2026-10-16** 版《App 審核指南》· 與 Apple 無關，不保證一定過審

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

## 快速開始

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents in one go
# or: ./install.sh claude | codex | agents | cursor /path/to/app-repo | ci /path/to/app-repo
```

接著在 AI 工具中開啟你的 App 專案，並說出以下其中一句：

- 「我要把 App 送上 Mac App Store 了，幫我檢查一下。」
- 「我被退件了，該怎麼辦？」（貼上 Apple 的訊息）
- 「幫我寫這個版本的審核備註（Review Notes）。」

AI 會找到你最新的封存檔、執行檢查、在專案中修正它能修正的地方，並告訴你 App Store Connect 裡有哪些需要調整。

你也可以自己執行腳本：

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # only the 5 worst findings
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # explain the rejection text on your clipboard
python3 $S/explain.py --rule 2.4.5         # what does a guideline mean?
```

## 真實輸出

來自 `tests/` 中的合成測試 App（已節錄）：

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

## 為什麼選擇這個工具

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

- **我需要了解 Xcode 的內部細節嗎？** 不需要。直接問你的 AI 工具；Skill 會告訴它該去哪裡找、該執行什麼。
- **我的程式碼會被傳送到別的地方嗎？** 不會。腳本只讀取本機檔案並輸出報告。
- **通過檢查就代表會過審嗎？** 不會。App Review 也會判斷設計、商業模式和實際行為。本工具包能幫你排除那些本來可以避免的退件。
- **規則從哪裡來？** 來自 Apple 的《App 審核指南》和開發者文件，以自己的話轉述；每條規則都附上來源連結。尚未查證的地方會標示「需核實」（needs verification）。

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

## 參與貢獻

**維護者提示：** 若要讓儲存庫被分享時顯示封面圖，請在 GitHub 開啟儲存庫 → *Settings* → *General* → *Social preview* → *Edit* → *Upload an image…*，然後選擇 `assets/social-preview.png`（1280×640）。

修改規則時需要附上 Apple 連結。真實的退件經驗歡迎放到 [cases/](cases/README.md)。詳見 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 授權

MIT © moastar。"App Store"、"Mac App Store"、"Xcode" 是 Apple Inc. 的商標。
