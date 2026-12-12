<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <b>日本語</b> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a></p>

# Mac App Store 審査対策キット：App Store リジェクトのチェッカー（Claude Code / Codex / Cursor 用 Skill）

<p align="center"><a href="https://github.com/moastar01/mac-appstore-review-kit/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/moastar01/mac-appstore-review-kit/tests.yml?branch=main&label=CI" alt="CI status"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/moastar01/mac-appstore-review-kit" alt="License: MIT"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/releases"><img src="https://img.shields.io/github/v/release/moastar01/mac-appstore-review-kit" alt="Latest release"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/README-EN%20%7C%20%E4%B8%AD%E6%96%87%20%7C%20%E6%97%A5%E6%9C%AC%E8%AA%9E%20%7C%20%ED%95%9C%EA%B5%AD%EC%96%B4%20%7C%20ES-blue" alt="README languages: English, Chinese, Japanese, Korean, Spanish"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Claude%20Code-skill-orange" alt="Claude Code skill"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Codex%20%7C%20Cursor-supported-lightgrey" alt="Codex and Cursor supported"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python 3.8+, no dependencies"></a></p>

**提出前に App Store のリジェクトを防ぎましょう。** AI コーディングツールが App Review ガイドライン（2.1、4.3、5.1.1、2.4.5）、Mac App Store のサンドボックスと Hardened Runtime、公証（ノータリゼーション）と Developer ID、プライバシーマニフェストと ITMS-91053 を踏まえてチェックするオープンソースの Skill と事前チェッカーです。macOS 優先、iOS にも対応。

<p align="center"><img src="assets/demo.gif" alt="ターミナル録画：preflight.py がサンプルの Mac アプリの問題を赤い FAIL 行と修正方法で示し、続いて explain.py がリジェクト通知を読み取り、該当ガイドラインを示し、次にすべきことを説明し、返信の下書きを作成する" width="900"></p>
<p align="center"><sub>このリポジトリのスクリプトを合成サンプルで実行した実際の出力です（約 16 秒）。GIF が再生されない場合は <a href="assets/demo.mp4">MP4 を見る</a>。再録画は <code>assets/demo/record.sh</code>。</sub></p>

**App Store Review Kit** は **Claude Code、Codex、Cursor** 向けのオープンソース（MIT）Skill と、依存ライブラリ不要の Python スクリプト 2 本です。提出前に Mac / iOS アプリを **App Review ガイドライン**に照らしてチェックし、**App Store のリジェクト**が届いたら内容を読み解きます。`preflight.py` は `.xcarchive`、`.app`、`.ipa`、Xcode プロジェクトを検査します（サンドボックスとエンタイトルメント、コード署名、Hardened Runtime、Info.plist、プライバシーマニフェストと required-reason API、目的文字列、メタデータ、スクリーンショット）。`explain.py` はリジェクトメールや ITMS エラーを該当ガイドラインに対応づけ、修正方法と App Store Connect への返信ドラフトを出力します。**Mac App Store を最優先**（ガイドライン 2.4.5 を詳しくカバー）しつつ iOS にも対応し、英語・中国語のルール 181 件を収録。すべてローカルで動作します。

**1 行でインストール：** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all` を実行し、AI ツールに *「提出する前にアプリをチェックして」* と伝えるだけです。

MIT · 制作 [moastar](https://moastar.com)（[@moastar01](https://x.com/moastar01)）· ルールは **2026-10-16** 版 App Review ガイドラインで確認 · Apple とは無関係で、審査通過を保証するものではありません

目次: [作った理由と対象となる方](#作った理由と対象となる方) · [機能](#機能) · [クイックスタート（30 秒）](#クイックスタート30-秒) · [実際の出力](#実際の出力) · [検出できる App Store のよくあるリジェクト理由](#検出できる-app-store-のよくあるリジェクト理由) · [他の App Store 審査対策 Skill との違い](#他の-app-store-審査対策-skill-との違い) · [よくある質問](#よくある質問) · [ロードマップ](#ロードマップ)

## 作った理由と対象となる方

App Store のリジェクトには、同じような原因が多く見られます。サンドボックス化されていないヘルパー、不要なエンタイトルメント、Mac App Store 版に残った Sparkle、あいまいな目的文字列、プライバシーマニフェストの宣言漏れ、メニューバーの機能が審査担当者に見つけてもらえない、など。そのたびに数日の再審査が必要になります。このキットは、AI コーディングツールにそれらを先にチェックさせ、リジェクトが届いたときも正しく読み解かせます。

**こんな方向けです：**

- **Mac App Store**（または iOS）に出す個人開発者・小規模チームで、リジェクトを減らしたい；
- **Claude Code、Codex、Cursor** を使っていて、AI に推測ではなく実際の審査ルールで動いてほしい；
- 同じアプリを **Developer ID（公証して自サイトで配布）と Mac App Store** の両方で出していて、2 つのビルドを取り違えがち；
- リジェクトメールや **ITMS-xxxxx のアップロードエラー**が届き、意味と返信方法を知りたい；
- **中国本土**から公開する（ICP 番号、簡体字中国語メタデータ、アカウント種別）：`references/china-mainland.md` を参照。

**このキットは**審査通過の保証でも、Apple の公式ガイドラインの代わりでも、Google Play 用ツールでもありません。

## 機能

- **事前チェッカー**（`preflight.py`）：`.xcarchive`、`.app`、`.ipa`、プロジェクトフォルダ、`Info.plist`、`.entitlements`、`PrivacyInfo.xcprivacy` に対応。署名とエンタイトルメントを Mach-O バイナリから直接読むため、Linux や CI でも動作します。Mac では `codesign --verify` と quarantine チェックも追加で実行します。
- **リジェクト解説**（`explain.py`）：Apple のメッセージを貼ると、該当ガイドライン、一致の確度、確認方法、修正方法、英語と中国語の返信ドラフトを出力します。ITMS コードも認識します。
- **構造化されたルール 181 件**（ガイドライン番号 105 種、macOS 向け 168、iOS 向け 166）。それぞれに意味、リジェクトの兆候、確認方法、修正方法、Apple のリンクを付けています（`data/rules.json`、英語＋中国語）。
- **Mac App Store ガイドライン 2.4.5 を詳しく：** アプリと**すべてのヘルパー、ログイン項目、XPC サービス**のサンドボックス、エンタイトルメントと一時的例外、ログイン時の自動起動、ライセンスキー、アップデータ、root 権限。
- **プライバシーマニフェストの検証：** required-reason API の 5 カテゴリと 17 の理由コード、SDK 専用コード、トラッキングドメイン、使っているのに未宣言の API、マニフェストのない framework。
- **署名と配布：** Developer ID と Apple Distribution 証明書、Hardened Runtime フラグ、プロビジョニングプロファイルの種類と有効期限、公証に関する注意。
- **メタデータとスクリーンショット：** 文字数制限（キーワードは UTF-8 バイト数）、Mac のスクリーンショットサイズ、アルファチャンネル、他プラットフォームへの言及。
- **テンプレート：** Review Notes、提出チェックリスト、`PrivacyInfo.xcprivacy`、エンタイトルメント、自分のアプリのリポジトリに入れられる GitHub Actions ワークフロー。
- **使い慣れた環境で：** Claude Code（`~/.claude/skills`）、Codex（`~/.codex/skills` と AGENTS.md スニペット）、Cursor（`.cursor/rules`）、共通の `~/.agents/skills`、または CI で Python を直接実行。
- **プライバシー重視：** アップロードなし、アカウント不要、API キー不要、Python 3.8 以上の標準ライブラリのみ。
- **README は 6 言語：** English、简体中文、繁體中文、日本語、한국어、Español。

## クイックスタート（30 秒）

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents をまとめて導入
# または: ./install.sh claude | codex | agents | cursor /path/to/app-repo | ci /path/to/app-repo
```

AI ツールでアプリのプロジェクトを開き、次のいずれかを伝えます。

- 「Mac App Store に提出する前にアプリをチェックして。」
- 「このリジェクトが来た、どうすればいい？」（Apple のメッセージを貼り付け）
- 「このバージョンの Review Notes を書いて。」

AI は最新のアーカイブを見つけてチェックを実行し、プロジェクト内で直せるものは修正し、App Store Connect で変更すべき点を伝えます。スクリプトを自分で実行することもできます。

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # 深刻な 5 件だけ表示
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # クリップボードのリジェクト文を解説
python3 $S/explain.py --rule 2.4.5         # ガイドラインの意味を調べる
```

## 仕組み

```mermaid
flowchart LR
    A[あなたのアプリ<br/>.xcarchive / .app / プロジェクト] --> B[preflight.py<br/>ビルドをチェック]
    M[App Store の説明文<br/>とスクリーンショット] --> B
    B --> C{FAIL あり?}
    C -- はい --> D[AI と一緒に修正<br/>各指摘に修正方法と Apple のリンク付き]
    D --> B
    C -- いいえ --> E[審査用メモを付けて提出<br/>templates/review-notes.md]
    E --> F{App Review}
    F -- 承認 --> G[リリース]
    F -- リジェクト --> H[explain.py<br/>リジェクト内容を読み解く]
    H --> I[該当ガイドライン、修正手順、<br/>返信の下書き EN + 中文]
    I --> D
```

すべてお使いのコンピューター上で動作します。何もアップロードしません。アカウントも API キーも不要で、Python 3.8 以上（Xcode を入れた macOS には標準搭載）以外の依存関係もありません。

## 実際の出力

このリポジトリの `tests/` にある合成テストアプリと合成のアップロードエラーに対してスクリプトを実行した出力です（抜粋）。`--lang zh` で中国語のレポートも出せます。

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

## 検出できる App Store のよくあるリジェクト理由

下表のガイドライン番号と ITMS コードはキットのルールライブラリ（`data/rules.json`）に基づいています。詳細と Apple のリンクは `python3 explain.py --rule <番号>` または[ガイド](https://moastar01.github.io/mac-appstore-review-kit/)（英語）を参照してください。

| ガイドライン / コード | 内容 | 自動チェック |
|---|---|:-:|
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 審査中にアプリがクラッシュ・フリーズ、またはバグがあった（2.1 App の完全性の定番） | — |
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 審査担当者がサインインできない：デモアカウントやデモモードがない | — |
| **[2.1(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | アプリ内課金が見つからない、バージョンに紐づいていない、または動作しない | — |
| **[2.4.5(i)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac アプリがサンドボックス化されていない（ヘルパーやログイン項目を含む）、または不要なエンタイトルメントを要求している | ✓ |
| **[2.4.5(iii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | ユーザーの同意なしにログイン時に起動する、または終了後もバックグラウンドで動き続ける | ✓ |
| **2.4.5(vi)** | Mac App Store 版にライセンス画面、シリアル番号、独自のコピー防止がある | ✓ |
| **[2.4.5(vii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac App Store 版に独自のアップデート機構（Sparkle など）がある | ✓ |
| **2.5.1** | バイナリに非公開 API やプライベートフレームワークが含まれている | ✓ |
| **2.5.14** | 同意と明確な表示なしに画面、キー入力、クリップボードを記録している | ✓ |
| **3.1.1** | デジタル機能のアンロックがアプリ内課金を通していない | ✓ |
| **3.1.2(c)** | サブスクリプションの購入画面に価格、期間、更新条件、利用規約・プライバシーポリシーへのリンクがない | — |
| **[4.2](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)** | 最低限の機能（4.2）：Web ラッパーである、またはネイティブの価値が少ない | — |
| **[4.3(a) / 4.3(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)** | スパム（4.3）：ほぼ同じアプリや Bundle ID が複数ある、または飽和カテゴリで独自性がない | — |
| **4.8** | サードパーティログインのみで、Sign in with Apple のような同等のプライバシー配慮型の選択肢がない | ✓ |
| **5.1.1(i)** | アプリ内または App Store Connect のプライバシーポリシーのリンクがない、または開けない | ✓ |
| **[5.1.1(ii)](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | 目的文字列があいまい、または空（例：NSCameraUsageDescription） | ✓ |
| **5.1.1(v)** | アカウント作成はできるが、アプリ内でのアカウント削除がない | ✓ |
| **5.2.5** | アイコンや UI が Finder などの Apple 製アプリとまぎらわしい | — |
| **[ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | アップロードメール：ITMS-91053「API 宣言がありません」。コードが required-reason API（UserDefaults、ファイルのタイムスタンプ、起動時間、ディスク容量、キーボード）を使っているが PrivacyInfo.xcprivacy に理由がない | ✓ |
| **[ITMS-91061](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | アップロードメール：ITMS-91061「プライバシーマニフェストがありません」。対象のサードパーティ SDK がマニフェストを同梱していない | ✓ |
| **[ITMS-90683](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | アップロードメール：ITMS-90683「目的文字列がありません」。許可が必要な API を参照しているが Info.plist に UsageDescription がない | ✓ |

<sub>✓ = `preflight.py` が自動でチェック、— = `explain.py`、参考資料、チェックリストでカバー。実際に通るかどうかは常に App Review の判断です。</sub>

## ガイド（Web サイト版）

キットの参考資料をもとにした短い実用ページ（英語）です。**[moastar01.github.io/mac-appstore-review-kit](https://moastar01.github.io/mac-appstore-review-kit/)** でも公開しています。

- [Guideline 2.1 App Completeness のリジェクトの直し方](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)
- [Guideline 4.3 Spam：重複アプリと飽和カテゴリ](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)
- [Guideline 4.2 Minimum Functionality](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)
- [Guideline 5.1.1 プライバシーと目的文字列](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)
- [プライバシーマニフェストと ITMS-91053 Missing API declaration](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)
- [Mac App Store のサンドボックス、エンタイトルメント、Hardened Runtime（2.4.5）](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)
- [公証、Developer ID と Mac App Store の違い](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)
- [App Review への返信とリジェクトへの異議申し立て](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)
- [Mac App Store 提出チェックリスト](https://moastar01.github.io/mac-appstore-review-kit/mac-app-store-submission-checklist/)
- [FAQ](https://moastar01.github.io/mac-appstore-review-kit/faq/)

## 会話の例

> **あなた：** メニューバーアプリを Mac App Store に提出しようとしています。チェックしてもらえますか？
> **AI：** *（最新の .xcarchive を見つけ、preflight.py を実行）* 修正が必須の問題が 3 つあります。ログイン項目のヘルパーがサンドボックス化されていない、Sparkle がまだ組み込まれている、デスクトップフォルダーの利用目的の説明が空です。エンタイトルメントと Info.plist はプロジェクト内で修正しました。Sparkle は App Store 用ターゲットから取り除く必要があります（変更は準備済みです。適用しましょうか？）。審査担当者にメニューバーアイコンの場所を伝える審査用メモもこちらです。

> **あなた：** *（貼り付け）* "Guideline 2.4.5(i) - Your app incorporates entitlements that are not needed..."
> **AI：** *（explain.py を実行）* 2 つのエンタイトルメント、`files.all` と一時的な例外についての指摘です。コードのどこでも `files.all` は必要ないので削除しました。例外は書き出し機能で使われているため、保存パネルとセキュリティスコープ付きブックマークに切り替えました。新しいビルドが必要です。以下が返信の下書きです。送信用の英語版と、内容確認用の中国語版があります。

> **あなた：** 我是个人开发者，第一次在中国大陆上架 Mac 应用，要注意什么？
> **AI：** 个人账号在商店显示你的法定姓名；想显示品牌名得用法人实体注册组织账号。ICP 备案号要和简体中文元数据一致，关键词 100 字节（约 33 个汉字）……需要你自己确认的地方我标了「需核实」。

## チェック項目

| 分野 | チェック内容 |
|---|---|
| Info.plist | 必須キー、未展開の $(VARS)、値の型の誤り、バージョン/ビルド番号の形式、カテゴリ、最小 OS、アイコン、暗号化キー、Sparkle のキー |
| 利用目的の説明（Purpose strings） | 空 / プレースホルダー / 短すぎる、プラットフォームの不一致、有効なエンタイトルメントや使用中の API に対する説明の欠落 |
| エンタイトルメント | アプリ本体**およびすべてのネストされたヘルパー / ログイン項目 / XPC / 拡張機能**のサンドボックス、get-task-allow、一時的な例外、files.all、network.server、Hardened Runtime の例外、App Group の形式 |
| 署名とプロファイル | 未署名 / ad-hoc、証明書の種類（Developer ID / 配布用 / 開発用）、Hardened Runtime フラグ、プロファイルの種類と有効期限、macOS での codesign 検証 |
| バイナリ | アーキテクチャ、SDK と最小 OS、iOS 系のアップロードに必要な SDK、アップデーター / 権限昇格のシンボル、破損した実行ファイル |
| プライバシーマニフェスト | 構造、5 つのカテゴリと 17 の理由コード、SDK 専用コード、トラッキングドメイン、宣言されていない使用、マニフェストのないフレームワーク |
| ソースコードのヒューリスティック | プライベートフレームワーク、ハードコードされたユーザーパス、審査検出フラグ（2.5.19）、ライセンスキー UI、ログイン項目、アクセシビリティ / 画面収録、サードパーティ決済、アカウント削除、同等の選択肢がないソーシャルログイン、Lorem ipsum、他プラットフォームへの言及 |
| アップロード前の確認 | com.apple.quarantine 属性（macOS）、1024 px のアイコン、icns |
| メタデータ | 長さ（キーワードは UTF-8 バイト数）、欠落フィールド、URL、HTML、価格に関する語句、他プラットフォーム、中国本土向けの AI ブランド名 |
| スクリーンショット | Mac のサイズ、アルファチャンネル、1 セットあたり 1〜10 枚 |

制限：ヒューリスティックなチェックは誤ることがあります。アプリの実行、デザインやビジネスモデルに関する判断、App Store Connect の設定の確認はできません。Linux/Windows では署名を解析するだけで、暗号学的な検証は行いません（その場合は Mac で実行してください）。

## 他の App Store 審査対策 Skill との違い

| | 本キット | [app-store-compliance](https://github.com/mjmirza/app-store-compliance) | [greenlight](https://github.com/RevylAI/greenlight) | [preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | [appstore-review-skill](https://github.com/devsemih/appstore-review-skill) |
|---|---|---|---|---|---|
| ルールライブラリ | **181 件の構造化ルール**、105 のガイドライン番号。各ルールに意味、リジェクトの兆候、確認方法、修正方法、Apple のリンクがあり、英語 + 中文（JSON） | 127 のリジェクトパターン + JSON の検出レシピ | 24 件のコードスキャンルール | 100 以上のガイドラインの索引 + 10 のチェックリスト | ルールドキュメント |
| Mac App Store 2.4.5 を深くカバー（ヘルパーを含むサンドボックス、ログイン項目、アップデーター、ライセンスキー、root） | ✓ | ◐ | — | ◐ チェックリスト | — |
| ビルド済みの **macOS .app / .xcarchive** をチェック | ✓ | — | — | — | — |
| バイナリからエンタイトルメントと署名を読み取り、Linux/CI でも動作 | ✓ | — | — | — | — |
| リジェクト文を貼り付け → ガイドライン + 修正方法 + 返信 | ✓ スクリプト、EN + 中文 | 異議申し立てのプレイブック | — | — | ✓ AI コマンド、EN |
| プライバシーマニフェストの理由コード検証 | ✓ | ? | ? | ガイダンス | ? |
| キーワードの**バイト**数上限、Mac のスクリーンショットサイズ | ✓ | ? | ? | — | ? |
| 中国本土（アカウント、ICP、許認可） | ✓ | ◐ | — | ◐ | — |
| ホールドアウトセット付きの評価スイート | ✓ | ? | ? | — | ✓ 評価あり |
| アプリのリポジトリ用の CI テンプレート | ✓ | ✓ フック | ✓ | — | — |
| Google Play | — | ✓ | ✓ | — | ✓ |
| ライセンス | MIT | ORA 2.3 | MIT | MIT | MIT |

2026-12-11 に各プロジェクトの README とファイル構成から確認しました。「?」= 未確認、「—」= 見つからず。詳細と、他のプロジェクトのほうが優れている点は [docs/comparison.md](docs/comparison.md) を参照してください。Android もリリースする場合は、Google Play 対応のツールのいずれかと本キットを併用してください。

## コミットごとに実行する（GitHub Actions）

```bash
./install.sh ci /path/to/your-app-repo     # copies the checker + .github/workflows/appstore-preflight.yml
```

コミットしてプッシュしてください。プッシュのたびにジョブのサマリーにレポートが出力され、FAIL があると失敗します。シークレットや証明書は不要です。設定（プロジェクトフォルダー、メタデータファイル、言語、strict モード）はワークフローファイルの先頭にあります。

## テストと評価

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

リジェクトメッセージは、このプロジェクトのために App Review の文体で作成した合成テキストであり、実際の事例ではありません。ホールドアウトセットはチューニング後に作成したもので、初回のスコアは 11/12（91.7%）でした。その後、見逃した 1 件を修正したため、100% という結果は楽観的なものと考えてください。テスト用データはすべてゼロから生成しています（ごく小さな Mach-O ファイル、偽のプロファイル）。実際のアプリ、証明書、アカウントのデータは含まれていません。`python3 tests/check_links.py` はすべての Apple リンクをチェックします（ネットワークが必要）。

## よくある質問

### Guideline 2.1（App の完全性）でリジェクトされたらどうすればいいですか？
2.1 は「審査担当者がアプリを使えなかった」場合の包括的な条項です。まっさらな Mac またはアカウント、最新の OS で再現し、クラッシュログをシンボリケートし、プレースホルダーを削除し、デモアカウントやデモモードを用意し、審査中はサーバーを稼働させ、アプリ内課金の商品がバージョンに紐づいていることを確認します（2.1(b)）。そのうえでビルド番号を上げ、App Store Connect で変更点を返信して再提出します。`python3 explain.py rejection.txt` が返信ドラフトを作ります。詳しいガイド（英語）：[Guideline 2.1](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)。

### ITMS-91053「Missing API declaration」とは何ですか？
App Store Connect のアップロード時メッセージです。コードまたはサードパーティ SDK が Apple の定める *required-reason API*（ファイルのタイムスタンプ、システム起動時間、ディスク容量、アクティブなキーボード、UserDefaults）を呼んでいるのに、`PrivacyInfo.xcprivacy` に承認された理由が宣言されていない場合に出ます。アプリと、必要な各 framework に `NSPrivacyAccessedAPITypes` を追加し、カテゴリと理由コード（自分のアプリだけが UserDefaults を使うなら `CA92.1` など）を記載します。`preflight.py` はカテゴリと理由コードを検証し、使っているのに未宣言の API も指摘します。Apple の記事は iOS 系プラットフォームを対象としているため、macOS 専用アプリは Apple の最新の記述を確認してください。ガイド：[プライバシーマニフェストと ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)。

### Mac アプリがサンドボックスでリジェクトされました（2.4.5(i)）。なぜですか？
Mac App Store のアプリはサンドボックス必須で、内包するすべてのヘルパー、ログイン項目、XPC サービスも対象です。よくある原因：ヘルパーに `com.apple.security.app-sandbox` がない、使っていないエンタイトルメント、`files.all`、一時的例外、説明のない `network.server`。不要なものを削除し、ユーザーが選択したファイルとセキュリティスコープ付きブックマークに切り替え、残るものは Review Notes で説明します。ガイド：[サンドボックスと Hardened Runtime](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)。

### Developer ID と Mac App Store の違いは？ 公証は必要ですか？
配布経路が 2 つあります。**Mac App Store：** App Review あり、サンドボックス必須、Apple Distribution / Mac App Distribution で署名、更新はストア経由のみ、デジタル機能のアンロックはアプリ内課金、公証は不要。**Developer ID（自サイト配布）：** App Review なし、サンドボックスは任意、Hardened Runtime と公証が必須、独自アップデータ（Sparkle など）が使えます。同じコードベースから別ターゲットで両方を出すアプリも多くあります。ガイド：[公証、Developer ID と Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)。

### App Review にはどう返信すればいいですか？
App Store Connect の Resolution Center で返信します。具体的に、聞かれたことにそのまま答え、何を変更したか・どう確認できるかを書きます。審査担当者の誤解なら、機能への行き方を説明し、短い画面収録を添えます。返信欄で早期審査を依頼せず、Apple の Contact Us フォームを使います。異議申し立ては App Review Board へ、アプリごとに 1 回です。キットには英語・中国語のテンプレート R1（修正済み）、R2（説明）、R3（情報提供）、A1（異議申し立て）があります。ガイド：[App Review への返信](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)。

### Guideline 4.3 Spam とは何で、どう対応すればいいですか？
4.3 は、ほぼ同じアプリが複数ある場合（4.3(a)）や、似たアプリであふれたカテゴリ（4.3(b)）が対象です。重複は 1 つのアプリにまとめ、アプリ内課金や設定で切り替えられるようにし、本当に異なる点を返信と Review Notes で説明します。ガイド：[Guideline 4.3](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)。

### Guideline 5.1.1（プライバシー）でリジェクトされる理由は？
よくある理由：アプリ内と App Store Connect にプライバシーポリシーのリンクがない、目的文字列があいまいまたは空、不要なデータの要求、アカウント作成はできるのにアプリ内でアカウント削除ができない、など。権限ごとに具体的な 1 文を書き、使う瞬間に要求してください。ガイド：[5.1.1 目的文字列](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)。

### Mac App Store 版で Sparkle は使えますか？
使えません。2.4.5(vii) により、Mac App Store のアプリはストア経由でのみ更新されます。Sparkle は Developer ID 版に残し、App Store 用ターゲットからは外してください。チェッカーは framework と `SUFeedURL` キーを検出します。

### Claude Code、Codex、Cursor で使えますか？
はい。`./install.sh claude` は Claude Code の Skill、`codex` は Codex の Skill（AGENTS.md スニペット付き）、`cursor` は自分のアプリのリポジトリに Cursor のルールと Skill、`agents` は共通の `~/.agents/skills`、`all` は最初の 3 つのユーザーレベル導入をまとめて行います。スクリプトは普通の Python なので、他のツールや CI からも実行できます。

### Xcode の内部事情を知っている必要がありますか？
いいえ。AI ツールに頼んでください。どこを見て何を実行すればよいかは Skill が AI に伝えます。

### コードはどこかに送信されますか？
いいえ。スクリプトはローカルファイルを読み取り、レポートを出力するだけです。アカウント不要、API キー不要、ネットワークアクセスなしです。

### Linux や Windows でも動きますか？
はい。Ubuntu 上の GitHub Actions でも動きます。そこでは署名を解析するだけで暗号学的な検証は行いません。`codesign --verify` と quarantine チェックは Mac で実行してください。

### チェックに通れば審査も通りますか？
いいえ。App Review はデザイン、ビジネスモデル、動作も判断します。本キットは、避けられるリジェクトをなくすためのものです。

### ルールはどこから来ていますか？
Apple の App Review ガイドラインと開発者ドキュメントを言い換えたもので、各ルールには出典へのリンクがあります。未確認の点には「needs verification」と記しています。

## ロードマップ

順不同・期日なしのアイデアです。Issue や Pull Request を歓迎します。

- 他の開発者からの匿名化した実際のリジェクト事例を [cases/](cases/README.md) に集める。
- `references/sources.md` に残っている「needs verification」項目を Apple の最新ページで確認する。
- App Store Connect のアップロード（ITMS）エラーをさらにルールとチェックに対応づける。
- visionOS、tvOS、watchOS 向けのチェックを追加する。
- GitHub Actions テンプレートに加えて fastlane と Xcode Cloud の例を追加する。

## 収録内容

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

## App Store 以外でも配布しますか？

**Developer ID** での配布（自社サイト、Homebrew、Sparkle アップデート）には姉妹プロジェクト **[Mac Release Kit](https://github.com/moastar01/mac-release-kit)** を使ってください。codesign、Hardened Runtime、notarytool、stapler、Gatekeeper、DMG/zip、Sparkle appcast の EdDSA、Homebrew cask をオフラインで検査し、公証エラーを解説します。このキットは App Store への提出と審査に集中します。

## コントリビュート

ルールの変更には Apple のリンクが必要です。実際のリジェクト体験は [cases/](cases/README.md) に投稿してください。[CONTRIBUTING.md](CONTRIBUTING.md) も参照してください。

## お役に立てたら

このキットでリジェクトや再審査を 1 回でも避けられたなら、リポジトリに ⭐ を付けていただけると、他の開発者が見つけやすくなります。リジェクトメールで困っている知人がいれば、このページを共有してください。匿名化した実際のリジェクト事例やルールの訂正が最も役立つ貢献です。[CONTRIBUTING.md](CONTRIBUTING.md) を参照してください。

## ライセンス

MIT © moastar。"App Store"、"Mac App Store"、"Xcode" は Apple Inc. の商標です。
