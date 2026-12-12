<p align="center">[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | **日本語** | [한국어](README.ko.md) | [Español](README.es.md)</p>

# App Store Review Kit（macOS 優先）

<p align="center"><img src="assets/demo.gif" alt="ターミナル録画：preflight.py がサンプルの Mac アプリの問題を赤い FAIL 行と修正方法で示し、続いて explain.py がリジェクト通知を読み取り、該当ガイドラインを示し、次にすべきことを説明し、返信の下書きを作成する" width="900"></p>
<p align="center"><sub>このリポジトリのスクリプトを合成サンプルで実行した実際の出力です（約 16 秒）。GIF が再生されない場合は <a href="assets/demo.mp4">MP4 を見る</a>。再録画は <code>assets/demo/record.sh</code>。</sub></p>

**これは何？** Claude Code、Codex、Cursor 向けの Skill と 2 つの小さなスクリプトです。提出前に、App Review と同じ観点で Mac / iOS アプリをチェックします。
**何ができる？** アプリがリジェクトされる原因（サンドボックス、エンタイトルメント、署名、プライバシー、メタデータ）を見つけ、リジェクトメールをわかりやすい言葉で説明し、英語と中国語の返信を作成します。
**1 行でインストール：** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all` を実行し、AI ツールに *「提出前にアプリをチェックして」* と伝えるだけです。

MIT · 作者 [moastar](https://moastar.com)（[@moastar01](https://x.com/moastar01)）· ルールは **2026-10-16** 版の App Review ガイドラインに基づいて確認済み · Apple とは関係なく、審査通過を保証するものではありません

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

## クイックスタート

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents in one go
# or: ./install.sh claude | codex | agents | cursor /path/to/app-repo | ci /path/to/app-repo
```

次に、AI ツールでアプリのプロジェクトを開き、次のいずれかを伝えてください。

- 「Mac App Store に提出する前に、アプリをチェックして。」
- 「リジェクトされたんだけど、どうすればいい？」（Apple のメッセージを貼り付ける）
- 「このバージョンの審査用メモ（Review Notes）を書いて。」

AI は最新のアーカイブを見つけ、チェックを実行し、プロジェクト内で直せるものを修正し、App Store Connect で変更すべき点を教えてくれます。

スクリプトを自分で実行することもできます。

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # only the 5 worst findings
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # explain the rejection text on your clipboard
python3 $S/explain.py --rule 2.4.5         # what does a guideline mean?
```

## 実際の出力

`tests/` の合成テストアプリでの実行結果です（一部省略）。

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

## このツールの強み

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

- **Xcode の内部事情を知っている必要がありますか？** いいえ。AI ツールに頼んでください。どこを見て何を実行すればよいかは Skill が AI に伝えます。
- **コードはどこかに送信されますか？** いいえ。スクリプトはローカルファイルを読み取り、レポートを出力するだけです。
- **チェックに通れば審査も通りますか？** いいえ。App Review はデザイン、ビジネスモデル、動作も判断します。本キットは、避けられるリジェクトをなくすためのものです。
- **ルールはどこから来ていますか？** Apple の App Review ガイドラインと開発者ドキュメントを言い換えたもので、各ルールには出典へのリンクがあります。未確認の点には「needs verification」と記しています。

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

## コントリビュート

**メンテナー向け：** リポジトリを共有したときにカバー画像を表示するには、GitHub でリポジトリを開き → *Settings* → *General* → *Social preview* → *Edit* → *Upload an image…* と進み、`assets/social-preview.png`（1280×640）を選択してください。

ルールの変更には Apple のリンクが必要です。実際のリジェクト体験は [cases/](cases/README.md) に投稿してください。[CONTRIBUTING.md](CONTRIBUTING.md) も参照してください。

## ライセンス

MIT © moastar。"App Store"、"Mac App Store"、"Xcode" は Apple Inc. の商標です。
