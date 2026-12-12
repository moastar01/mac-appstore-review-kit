<p align="center"><a href="README.md">English</a> | <b>简体中文</b> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <a href="README.es.md">Español</a></p>

# Mac App Store 上架审核工具包：App Store 审核被拒检查器，Claude Code / Codex / Cursor 通用 Skill

<p align="center"><a href="https://github.com/moastar01/mac-appstore-review-kit/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/moastar01/mac-appstore-review-kit/tests.yml?branch=main&label=CI" alt="CI status"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/moastar01/mac-appstore-review-kit" alt="License: MIT"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/releases"><img src="https://img.shields.io/github/v/release/moastar01/mac-appstore-review-kit" alt="Latest release"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/README-EN%20%7C%20%E4%B8%AD%E6%96%87%20%7C%20%E6%97%A5%E6%9C%AC%E8%AA%9E%20%7C%20%ED%95%9C%EA%B5%AD%EC%96%B4%20%7C%20ES-blue" alt="README languages: English, Chinese, Japanese, Korean, Spanish"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Claude%20Code-skill-orange" alt="Claude Code skill"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Codex%20%7C%20Cursor-supported-lightgrey" alt="Codex and Cursor supported"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python 3.8+, no dependencies"></a></p>

**提交前先查一遍，避开 App Store 审核被拒。** 开源的上架避坑 Skill + 预检脚本，让 AI 编程工具按《App 审核指南》（2.1、4.3、5.1.1、2.4.5）帮你检查：Mac 沙盒与 Hardened Runtime、公证与 Developer ID、隐私清单与 ITMS-91053。Mac 上架优先，也支持 iOS。

<p align="center"><img src="assets/demo.zh-CN.gif" alt="终端录屏：preflight.py 把示例 Mac App 的问题用红色 FAIL 列出并给出修改建议；explain.py 读懂一封被拒信，指出对应条款、下一步该做什么，并写好回复草稿" width="900"></p>
<p align="center"><sub>全部是本仓库脚本在示例数据上的真实输出，约 17 秒。GIF 不动？<a href="assets/demo.zh-CN.mp4">看 MP4 版</a>。想重录：<code>assets/demo/record.sh</code>。</sub></p>

**App Store 上架审核工具包**是一个开源（MIT）的 **Claude Code、Codex、Cursor** Skill，外加两个零依赖的 Python 脚本：提交前按《App 审核指南》检查你的 Mac / iOS App，被拒后再帮你**读懂 App Store 审核被拒邮件**。`preflight.py` 能检查 `.xcarchive`、`.app`、`.ipa` 或 Xcode 工程（沙盒与权限、代码签名、Hardened Runtime、Info.plist、隐私清单与必须声明理由的 API、权限用途说明、商店文案、截图）；`explain.py` 把被拒邮件或 ITMS 上传错误对应到具体条款，给出修改办法，并写好回复 App Store Connect 的草稿。**Mac 上架优先**（深入覆盖 2.4.5），同时支持 iOS，内置 181 条中英双语规则，全部在本地运行。

**一行安装：** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`，然后对 AI 说一句「帮我检查这个 App 能不能过审」。

MIT 开源 · 作者 [moastar](https://moastar.com)（[@moastar01](https://x.com/moastar01)）· 规则对照 **2026-10-16** 版《App 审核指南》· 与 Apple 无关，不保证一定过审

快速跳转: [为什么做这个，适合谁用](#为什么做这个适合谁用) · [功能一览](#功能一览) · [30 秒快速上手](#30-秒快速上手) · [真实输出](#真实输出) · [它能帮你查出的常见 App Store 审核被拒原因](#它能帮你查出的常见-app-store-审核被拒原因) · [和同类上架审核 Skill 有什么不同](#和同类上架审核-skill-有什么不同) · [常见问题](#常见问题) · [路线图](#路线图)

## 为什么做这个，适合谁用

很多 App Store 审核被拒都出在同一小撮原因上：辅助进程没开沙盒、多申请了不需要的权限、Mac App Store 版本里忘了去掉 Sparkle 更新器、权限用途说明写得太笼统、隐私清单漏声明、审核员找不到菜单栏里的功能。每被拒一次就要多等几天。这个工具包让 AI 编程工具先替你把这些坑查一遍，万一还是被拒，也能读懂被拒原因。

**适合你，如果你：**

- 是个人开发者或小团队，要做 **Mac 上架**（或 iOS 上架），想少被拒几次；
- 在用 **Claude Code、Codex 或 Cursor**，希望 AI 按真实的审核规则办事，而不是凭感觉；
- 同一个 App 既发 **Developer ID（公证后自己官网分发）又上 Mac App Store**，总是搞混两个包；
- 刚收到被拒邮件，或看到 **ITMS-xxxxx 上传报错**，想知道什么意思、怎么回复；
- 从**中国大陆**上架（ICP 备案号、简体中文元数据、账号类型）：见 `references/china-mainland.md`。

**它不是**过审保证，不能代替你阅读 Apple 官方指南，也不是 Google Play 工具。

## 功能一览

- **上架预检脚本**（`preflight.py`）：支持 `.xcarchive`、`.app`、`.ipa`、工程文件夹、`Info.plist`、`.entitlements`、`PrivacyInfo.xcprivacy`。直接从 Mach-O 二进制读取签名和权限，所以在 Linux 和 CI 上也能跑；在 Mac 上还会加做 `codesign --verify` 和 quarantine 检查。
- **被拒邮件解读**（`explain.py`）：粘贴 Apple 的原文，得到对应条款、匹配把握、检查方法、修改办法，以及中英文回复草稿，能识别 ITMS 代码。
- **181 条结构化规则**，覆盖 105 个条款编号，168 条适用 macOS、166 条适用 iOS，每条都有含义、被拒迹象、检查方法、修改办法和 Apple 官方链接（`data/rules.json`，中英双语）。
- **深入 Mac App Store 2.4.5：** App 以及**每个辅助进程、登录项、XPC 服务**的沙盒、权限与临时例外、开机自启、License 序列号、更新器、root 提权。
- **隐私清单校验：** 5 个必须声明理由的 API 类别和 17 个理由代码、仅限 SDK 的代码、跟踪域名、用了但没声明的 API、缺少隐私清单的 framework。
- **签名与分发：** Developer ID 与 Apple Distribution 证书、Hardened Runtime 标志、描述文件类型与有效期、公证说明。
- **商店文案与截图：** 字段长度（关键词按 UTF-8 字节数算）、Mac 截图尺寸、透明通道、是否提到其他平台。
- **模板：** 审核备注（Review Notes）、提交清单、`PrivacyInfo.xcprivacy`、权限文件、可放进你自己 App 仓库的 GitHub Actions 工作流。
- **在你常用的工具里就能用：** Claude Code（`~/.claude/skills`）、Codex（`~/.codex/skills` 加 AGENTS.md 片段）、Cursor（`.cursor/rules`）、通用的 `~/.agents/skills`，或者在 CI 里直接跑 Python。
- **完全本地：** 不上传、不注册、不要 API Key，只用 Python 3.8+ 标准库。
- **README 有 6 种语言：** English、简体中文、繁體中文、日本語、한국어、Español。

## 30 秒快速上手

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # 一次装好 Claude Code + Codex + ~/.agents
# 或者：./install.sh claude | codex | agents | cursor /你的App仓库 | ci /你的App仓库
```

在 AI 工具里打开你的 App 工程，说下面任意一句：

- 「我要提交 Mac App Store 了，帮我检查一下。」
- 「我被拒了，该怎么办？」（把 Apple 的邮件原文贴进去）
- 「帮我写这个版本的审核备注。」

AI 会找到最新的归档、跑检查、能改的直接在你的工程里改，并告诉你 App Store Connect 里要改什么。你也可以自己跑脚本：

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive --lang zh
python3 $S/preflight.py path/to/MyAppProject --lang zh
python3 $S/preflight.py MyApp.app --top 5   # 只看最严重的 5 条
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py - --lang zh # 解读剪贴板里的被拒邮件
python3 $S/explain.py --rule 2.4.5          # 这个条款到底什么意思？
```

## 它是怎么工作的

```mermaid
flowchart LR
    A[你的 App<br/>.xcarchive / .app / 工程] --> B[preflight.py<br/>体检]
    M[商店文案和截图] --> B
    B --> C{有 FAIL 吗}
    C -- 有 --> D[AI 和你一起改<br/>每条都有改法和 Apple 原文链接]
    D --> B
    C -- 没有 --> E[带上审核备注提交<br/>templates/review-notes.md]
    E --> F{App Review}
    F -- 通过 --> G[上架]
    F -- 被拒 --> H[explain.py<br/>解读被拒内容]
    H --> I[对应条款、修改步骤、<br/>中英文回复草稿]
    I --> D
```

全部在你自己电脑上运行，不上传任何东西。不用注册账号、不用 API Key，只需要 Python 3.8 以上（装了 Xcode 的 Mac 自带）。

## 真实输出

下面是在本仓库的 `tests/` 合成测试 App 和一条合成的上传报错上，直接运行脚本得到的输出（已节选，加 `--lang zh` 出中文报告）：

```text
$ python3 preflight.py BadMac.app --top 8
App Store 上架预检  BadMac.app  [macos]

✗ FAIL CFBundleIdentifier 里还有未展开的构建变量：$(PRODUCT_BUNDLE_IDENTIFIER)
         → 打包产物里必须是最终值，检查对应的 Build Setting。
✗ FAIL CFBundleShortVersionString「1.0 beta」不是用点分隔的整数
         → 改成 1.2.0 这种只含数字和点的格式。
         ↗ https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring
✗ FAIL CFBundleVersion「build-7」不是 1~3 段点分隔整数
         → 改成 42 或 1.0.42 这种格式，每次上传都要递增。
         ↗ https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion
✗ FAIL 没有找到 App 图标声明（CFBundleIconName / CFBundleIconFile）
         → 在 Assets 里添加 AppIcon，并在 target 中设为 App Icon。
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.1
✗ FAIL 检测到 Sparkle 或自带更新机制（Info.plist SUFeedURL/SUPublicEDKey） [2.4.5(vii)]
         → Mac App Store 应用只能通过商店更新（2.4.5(vii)），把更新框架从商店版 target 移除。
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5
✗ FAIL NSCameraUsageDescription 为空或是占位文本：「」 [5.1.1]
         → 写清楚访问什么、对用户有什么用。空的或笼统的说明是 5.1.1 常见被拒原因。
         ↗ https://developer.apple.com/documentation/bundleresources/protected-resources
✗ FAIL 签名身份看起来是：Developer ID Application
         → Developer ID 用于商店外分发（配合公证）。上架请通过 App Store Connect / Mac App Distribution 导出。
✗ FAIL 未开启 App Sandbox（com.apple.security.app-sandbox） [2.4.5(i)]
         → Mac App Store 应用必须开启沙盒（审核指南 2.4.5(i)）。在 Signing & Capabilities 添加 App Sandbox。
         ↗ https://developer.apple.com/documentation/security/app-sandbox
         … 另有 31 条未显示（去掉 --top 可看全部）

结果：FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
通过检查不代表一定过审，App Review 还会人工判断。
看懂某一条：python3 explain.py --rule <条款号，如 2.4.5>
```

```text
$ cat upload-error.txt
ITMS-91053: Missing API declaration - Your app's code in the "Demo Notes" file references one or
more APIs that require reasons, including the following API categories:
NSPrivacyAccessedAPICategoryUserDefaults. While no action is required at this time, starting May 1,
2024, when you upload a new app or app update, you must include a NSPrivacyAccessedAPITypes array in
your app's privacy manifest to provide approved reasons for these APIs.

$ python3 explain.py upload-error.txt --app "Demo Notes" --app-version "1.2.0 (42)"
== 被拒内容解读 ==
类型：上传问题
下一步：上传/处理问题：修复构建或 Info.plist 后重新上传，不需要回复审核员。
提到的键/代码：ITMS-91053, NSPrivacyAccessedAPICategoryUserDefaults

1. [5.1.1] 隐私清单缺少 API 声明
   可信度：中（根据关键词推断；命中：Missing API declaration, NSPrivacyAccessedAPIType, privacy manifest, NSPrivacyAccessedAPICategory）
   含义：代码或 SDK 用到 required-reason API（文件时间戳、开机时间、磁盘空间、当前键盘、UserDefaults）时，必须在 PrivacyInfo.xcprivacy 中声明类别和批准理由。Apple 文档列出的平台是 iOS、iPadOS、tvOS、visionOS、watchOS。
   怎么查：运行 preflight.py，它会校验类别、理由代码并找出未声明的使用。
   怎么改：在 App target 中添加 PrivacyInfo.xcprivacy（templates/ 有模板），选择匹配的理由代码，升级自带清单的 SDK。
   脚本检查项：pm_missing, pm_bad_cat, pm_bad_reason, pm_sdk_reason, pm_no_reasons, pm_undeclared, pm_framework
   ↗ https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api

(the output continues with reply drafts in English and Chinese)
```

```text
$ python3 explain.py --rule 4.3
1. [4.3(a)] 重复提交：同一 App 多个 Bundle ID
   含义：不要提交多个本质相同的 App（按城市、主题拆分），应合并为一个，用内购或设置区分。
   怎么查：与你的其他 App 对比功能和二进制。
   怎么改：合并为一个 App；如确实不同，说明差异。
   ↗ https://developer.apple.com/app-store/review/guidelines/#4.3

2. [4.3(b)] 重复提交：饱和品类缺乏独特价值
   含义：与市面上大量同类 App 无明显差别（手电筒、算命、交友、壁纸等）会被拒，除非体验独特且高质量。
   怎么查：列出与该品类前 5 名相比的独特之处。
   怎么改：增加差异化功能，在回复和审核备注中清楚说明。
   ↗ https://developer.apple.com/app-store/review/guidelines/#4.3
```

## 它能帮你查出的常见 App Store 审核被拒原因

下表的条款编号和 ITMS 代码都来自工具包的规则库（`data/rules.json`）。每条的详细说明和 Apple 链接：`python3 explain.py --rule <编号>`，或看[上架避坑指南](https://moastar01.github.io/mac-appstore-review-kit/)。

| 条款 / 代码 | 是什么问题 | 自动检查 |
|---|---|:-:|
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 审核时 App 闪退、卡死或有明显 bug（最典型的 2.1 App 完整性被拒） | — |
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 审核员登录不了：没有提供演示账号或演示模式 | — |
| **[2.1(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | 内购商品找不到、没随版本提交，或购买不可用 | — |
| **[2.4.5(i)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac App 没开沙盒（包括辅助进程、登录项），或申请了用不到的权限 | ✓ |
| **[2.4.5(iii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | 未经用户同意就开机自启，或退出后进程还在后台运行 | ✓ |
| **2.4.5(vi)** | Mac App Store 版本里带有 License 界面、序列号或自制的防盗版机制 | ✓ |
| **[2.4.5(vii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mac App Store 版本里自带更新机制（Sparkle 等） | ✓ |
| **2.5.1** | 二进制里发现非公开 API 或私有 framework | ✓ |
| **2.5.14** | 未经同意、也没有明显提示就录制屏幕、键盘输入或剪贴板 | ✓ |
| **3.1.1** | 数字功能的解锁没有走 App 内购买（IAP） | ✓ |
| **3.1.2(c)** | 订阅付费页缺少价格、周期、续订说明，或缺少使用条款 / 隐私政策链接 | — |
| **[4.2](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)** | 最低功能要求：只是网页套壳，或原生价值太少（4.2） | — |
| **[4.3(a) / 4.3(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)** | 4.3 垃圾应用 / 重复应用：多个几乎一样的 App 或 Bundle ID，或在饱和品类里没有独特价值 | — |
| **4.8** | 有第三方登录却没有同等的隐私友好选项（如通过 Apple 登录） | ✓ |
| **5.1.1(i)** | App 内或 App Store Connect 里隐私政策链接缺失或打不开 | ✓ |
| **[5.1.1(ii)](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | 权限用途说明太笼统或为空（例如 NSCameraUsageDescription） | ✓ |
| **5.1.1(v)** | 支持注册账号却没有在 App 内提供删除账号 | ✓ |
| **5.2.5** | 图标或界面和苹果自家 App（如访达）过于相似 | — |
| **[ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | 上传邮件：ITMS-91053「缺少 API 声明」。代码用到了必须声明理由的 API（UserDefaults、文件时间戳、开机时间、磁盘空间、键盘），PrivacyInfo.xcprivacy 里没写理由 | ✓ |
| **[ITMS-91061](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | 上传邮件：ITMS-91061「缺少隐私清单」。清单名单里的第三方 SDK 没带隐私清单 | ✓ |
| **[ITMS-90683](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | 上传邮件：ITMS-90683「缺少权限用途说明」。引用了需要授权的 API，但 Info.plist 里没有对应的 UsageDescription | ✓ |

<sub>✓ = `preflight.py` 会自动检查；— = 由 `explain.py`、参考文档和清单覆盖。具体能否通过，始终以 App Review 的判断为准。</sub>

## 上架避坑指南（网站版）

根据工具包参考文档写成的简短实用页面（英文），同步发布在 **[moastar01.github.io/mac-appstore-review-kit](https://moastar01.github.io/mac-appstore-review-kit/)**：

- [Guideline 2.1 App Completeness：App 完整性被拒怎么办](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)
- [Guideline 4.3 Spam：重复应用 / 垃圾应用被拒](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)
- [Guideline 4.2 最低功能要求](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)
- [Guideline 5.1.1 隐私与权限用途说明](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)
- [隐私清单与 ITMS-91053 缺少 API 声明](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)
- [Mac App Store 沙盒、权限与 Hardened Runtime（2.4.5）](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)
- [公证、Developer ID 与 Mac App Store 的区别](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)
- [怎么回复 App Review、怎么申诉](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)
- [Mac App Store 上架提交清单](https://moastar01.github.io/mac-appstore-review-kit/mac-app-store-submission-checklist/)
- [常见问题](https://moastar01.github.io/mac-appstore-review-kit/faq/)

## 对话示例

> **你：** 我的菜单栏 App 要提交 Mac App Store 了，帮我看看。
> **AI：**（找到最新的 .xcarchive，运行 preflight.py）有 3 个必须改的：登录项 helper 没开沙盒、Sparkle 还在包里、桌面文件夹的权限说明是空的。权限和 Info.plist 我已经在项目里改好了；Sparkle 需要从商店版 target 里去掉，改动我准备好了，要我直接改吗？另外附上审核备注，写明了菜单栏图标在哪。

> **你：**（贴上）"Guideline 2.4.5(i) - Your app incorporates entitlements that are not needed..."
> **AI：**（运行 explain.py）说的是两个权限：`files.all` 和一个临时例外。代码里没有地方需要 `files.all`，已删除；临时例外是导出功能在用，已改成「保存面板 + 安全书签」。这次要上传新构建。下面是回复草稿：英文版用来提交，中文版给你核对。

> **你：** 我是个人开发者，第一次在中国大陆上架 Mac 应用，要注意什么？
> **AI：** 个人账号在商店显示的是你的法定姓名；想显示品牌名，需要用法人实体注册组织账号。ICP 备案号要和简体中文元数据一致；关键词上限 100 字节，大约 33 个汉字……需要你自己确认的地方我都标了「需核实」。

## 查哪些东西

| 方面 | 内容 |
|---|---|
| Info.plist | 必填项、没展开的 $(变量)、值类型错误、版本号/构建号格式、分类、最低系统、图标、加密声明、Sparkle 配置 |
| 权限说明 | 空的/占位的/太短、平台不对、开了权限或用了 API 却没写说明 |
| 权限（entitlements） | 主 App **以及每个内嵌 helper、登录项、XPC、扩展**的沙盒，get-task-allow，临时例外，files.all，network.server，Hardened Runtime 例外，App Group 格式 |
| 签名与描述文件 | 没签名 / ad-hoc，证书类型（Developer ID / 分发 / 开发），Hardened Runtime，描述文件类型和过期时间，Mac 上用 codesign 校验 |
| 二进制 | 架构、SDK 和最低系统、iOS 系列上传的 SDK 要求、更新器 / 提权调用、可执行文件损坏 |
| 隐私清单 | 结构、5 个类别和 17 个理由代码、仅限 SDK 的代码、追踪域名、用了没声明、没带清单的框架 |
| 源码风险（启发式） | 私有框架、写死的用户路径、审核检测开关（2.5.19）、序列号界面、登录项、辅助功能/录屏、第三方支付、删除账号、第三方登录缺少同等选项、Lorem ipsum、提到其他平台 |
| 上传前 | com.apple.quarantine 隔离属性（Mac）、1024 图标、icns |
| 商店文案 | 长度（关键词按 UTF-8 字节算）、缺字段、网址、HTML、价格用语、其他平台、面向中国大陆的 AI 品牌名 |
| 截图 | Mac 尺寸、透明通道、每组 1–10 张 |

局限：启发式检查可能误报；它不能运行你的 App，也判断不了设计和商业模式，看不到 App Store Connect 里的设置。在 Linux/Windows 上只解析签名、不做密码学校验（要完整校验请在 Mac 上跑）。

## 和同类上架审核 Skill 有什么不同

| | 本项目 | [app-store-compliance](https://github.com/mjmirza/app-store-compliance) | [greenlight](https://github.com/RevylAI/greenlight) | [preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | [appstore-review-skill](https://github.com/devsemih/appstore-review-skill) |
|---|---|---|---|---|---|
| 规则库 | **181 条结构化规则**，覆盖 105 个条款号；每条有含义、被拒表现、怎么查、怎么改、官方链接，中英双语（JSON） | 127 种被拒模式 + JSON 检测配方 | 24 条代码扫描规则 | 100+ 条款索引 + 10 份清单 | 规则文档 |
| Mac App Store 2.4.5 深度覆盖（含 helper 沙盒、登录项、更新器、序列号、提权） | ✓ | ◐ | — | ◐ 清单 | — |
| 检查打包好的 **macOS .app / .xcarchive** | ✓ | — | — | — | — |
| 直接从二进制读权限和签名，Linux/CI 也能跑 | ✓ | — | — | — | — |
| 贴被拒内容 → 条款 + 改法 + 回复 | ✓ 脚本，中英双语 | 申诉手册 | — | — | ✓ AI 命令，英文 |
| 隐私清单理由代码校验 | ✓ | ? | ? | 指引 | ? |
| 关键词按**字节**算、Mac 截图尺寸 | ✓ | ? | ? | — | ? |
| 中国大陆（账号、ICP、许可证） | ✓ | ◐ | — | ◐ | — |
| 带留出集的自动评测 | ✓ | ? | ? | — | ✓ 有评测 |
| 给你 App 仓库用的 CI 模板 | ✓ | ✓ hooks | ✓ | — | — |
| Google Play | — | ✓ | ✓ | — | ✓ |
| 许可证 | MIT | ORA 2.3 | MIT | MIT | MIT |

2026-12-11 根据各项目 README 和文件结构核对；「?」= 没核对，「—」= 没找到。别人做得更好的地方也写在 [docs/comparison.md](docs/comparison.md)。如果你还要上 Google Play，可以和支持安卓的工具一起用。

## 每次提交自动检查（GitHub Actions）

```bash
./install.sh ci 你的App仓库路径     # 复制检查脚本和 .github/workflows/appstore-preflight.yml
```

提交并推送即可。每次推送都会在 Actions 页面生成报告，有 FAIL 就标红。不需要任何密钥或证书。工程目录、文案文件、报告语言、严格模式都在工作流文件顶部改。

## 测试与评测

```bash
python3 -m unittest            # 34 个测试
python3 tests/run_eval.py      # 给整个工具包打分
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

被拒样例都是为本项目按 App Review 的行文风格写的模拟文本，不是真实案例。留出集是调好匹配规则之后才写的，第一次跑是 11/12（91.7%），漏掉的那条修好了，所以 100% 偏乐观。测试数据全部从零生成（极小的 Mach-O 文件、假描述文件），不含任何真实 App、证书或账号。`python3 tests/check_links.py` 可以检查所有 Apple 链接是否有效（需要联网）。

## 常见问题

### 2.1 App 完整性（App Completeness）被拒怎么办？
2.1 是「审核员没法正常使用你的 App」的兜底条款。在干净的 Mac 或账号、最新系统上复现问题，符号化崩溃日志，去掉占位内容，给审核员提供演示账号或演示模式，审核期间保持服务器可用，并确认内购商品已随版本提交（2.1(b)）。然后提高构建号，在 App Store Connect 里回复你改了什么，再重新提交。`python3 explain.py rejection.txt --lang zh` 可以帮你起草回复。详细指南（英文）：[Guideline 2.1](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)。

### ITMS-91053「缺少 API 声明」是什么意思？
这是 App Store Connect 的上传提示：你的代码或第三方 SDK 调用了 Apple 要求「必须声明理由」的 API（文件时间戳、开机时间、磁盘空间、活动键盘、UserDefaults），但 `PrivacyInfo.xcprivacy`（隐私清单）里没有给出获批的理由。在 App 以及每个需要的 framework 里加上 `NSPrivacyAccessedAPITypes`，写明类别和理由代码（例如只有自己 App 用 UserDefaults 就填 `CA92.1`）。`preflight.py` 会校验类别和理由代码，并提示你用了但没声明的 API。Apple 文章明确列出的是 iOS 系平台；纯 macOS App 的执行范围请以 Apple 当前说明为准。指南：[隐私清单与 ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)。

### Mac App 因为沙盒被拒（2.4.5(i)）怎么办？
Mac App Store 的 App 必须开启沙盒，包括 App 内每一个辅助进程、登录项和 XPC 服务。常见原因：辅助进程没有 `com.apple.security.app-sandbox`、申请了用不到的权限、`files.all`、临时例外（temporary exception）、用了 `network.server` 却没说明。把用不到的删掉，改用「用户选择的文件 + security-scoped bookmark」，剩下的在审核备注里解释清楚。指南：[沙盒与 Hardened Runtime](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)。

### Developer ID 和 Mac App Store 有什么区别？要不要公证？
这是两条不同的分发渠道。**Mac App Store：** 要过 App Review、必须开沙盒、用 Apple Distribution / Mac App Distribution 签名、只能通过商店更新、数字功能解锁要用内购；不需要公证。**Developer ID（自己官网分发）：** 不经 App Review、沙盒可选、必须开 Hardened Runtime 并做公证（notarization）、可以用自己的更新器（比如 Sparkle）。很多 App 同一份代码、用不同 target 同时发两个渠道。指南：[公证、Developer ID 与 Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)。

### 怎么回复 App Review？怎么申诉？
在 App Store Connect 的 Resolution Center 里回复，写具体，问什么答什么，说清楚改了什么、怎么验证。如果是审核员误解了，就写明功能入口，并附一段简短的录屏。不要在回复里要求加急审核，加急要走 Apple 的 Contact Us 表单。申诉提交给 App Review Board，每个 App 一次。工具包里有中英文模板：R1（已修复）、R2（澄清）、R3（补充信息）、A1（申诉）。指南：[怎么回复 App Review](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)。

### 4.3 垃圾应用 / 重复应用被拒是什么意思？怎么回应？
4.3 针对的是几个几乎一样的 App（4.3(a)），以及满是同质化 App 的品类（4.3(b)）。把重复的 App 合并成一个，用内购或设置区分；在回复和审核备注里说清楚真正不同的地方。指南：[Guideline 4.3](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)。

### 5.1.1 隐私条款被拒是为什么？
常见原因：App 内和 App Store Connect 里没有隐私政策链接、权限用途说明太笼统或为空、申请了用不到的数据、支持注册账号却没有 App 内删除账号。每个权限写一句具体的话，并在用到的那一刻再申请。指南：[5.1.1 权限用途说明](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)。

### Mac App Store 版本能用 Sparkle 吗？
不能。2.4.5(vii) 规定 Mac App Store 的 App 只能通过 Mac App Store 更新。Sparkle 留在 Developer ID 版本里，App Store 的 target 里去掉；检查器会标出 framework 和 `SUFeedURL`。

### 支持 Claude Code、Codex 和 Cursor 吗？
支持。`./install.sh claude` 装成 Claude Code Skill，`codex` 装成 Codex Skill 并给出 AGENTS.md 片段，`cursor` 往你的 App 仓库里加 Cursor 规则和 Skill，`agents` 用通用的 `~/.agents/skills` 目录，`all` 一次装好前三个用户级安装。脚本就是普通 Python，别的工具或你的 CI 也能直接跑。

### 我需要懂 Xcode 的内部细节吗？
不需要。直接跟 AI 说就行，Skill 会告诉 AI 去哪里看、跑什么。

### 我的代码会被上传吗？
不会。脚本只读取本地文件并打印报告。不用注册、不用 API Key、不联网。

### 能在 Linux 或 Windows 上运行吗？
可以，包括 Ubuntu 上的 GitHub Actions。这些系统上只解析签名结构，不做密码学校验；要做 `codesign --verify` 和 quarantine 检查，请在 Mac 上运行。

### 检查通过就一定过审吗？
不一定。App Review 还会评判设计、商业模式和实际行为。工具包只负责消除可以避免的被拒。

### 规则从哪来的？
来自 Apple《App 审核指南》和开发者文档，用自己的话转述，每条规则都附出处链接。没核实的地方标注「需核实」。

## 路线图

下面是一些想法，不分先后，也没有时间表，欢迎提 issue 和 PR。

- 收集其他开发者匿名的真实被拒案例，放进 [cases/](cases/README.md)。
- 对照 Apple 当前页面，核实 `references/sources.md` 里剩下的「需核实」项。
- 把更多 App Store Connect 上传（ITMS）报错对应到规则和检查。
- 增加 visionOS、tvOS、watchOS 的检查。
- 在 GitHub Actions 模板之外，补充 fastlane 和 Xcode Cloud 的示例。

## 目录

```text
skills/appstore-review/
  SKILL.md            给 AI 看的入口：什么时候用、步骤、输出格式
  scripts/            preflight.py（体检）、explain.py（解读被拒、查规则、写回复）
  data/rules.json     181 条规则，中英双语，机器可读
  references/         Mac、隐私、文案与截图、上架流程、被拒处理、回复模板、中国大陆、来源
  templates/          审核备注、检查清单、metadata.json、PrivacyInfo.xcprivacy、entitlements、GitHub Actions
integrations/         Cursor 规则、Codex 的 AGENTS.md 片段
assets/               演示动画（GIF/MP4，中英文）、GitHub 封面图；assets/demo/ 可一键重录
tests/                单元测试、评测、合成测试数据、链接检查
cases/                匿名真实案例（欢迎投稿）
docs/comparison.md    竞品对比与来源
```

## 也要在 App Store 之外发布？

**Developer ID** 分发（官网下载、Homebrew、Sparkle 自动更新）请用姊妹项目 **[Mac Release Kit](https://github.com/moastar01/mac-release-kit)**：离线检查 codesign、Hardened Runtime、notarytool 公证、stapler 装订、Gatekeeper、DMG/zip、Sparkle appcast EdDSA 签名和 Homebrew cask，并用中英文解读公证报错。本工具专注于 App Store 提交和审核。

## 参与贡献

改规则要附 Apple 链接。真实被拒经历欢迎放到 [cases/](cases/README.md)。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 如果它帮到了你

如果这个工具包帮你少被拒了一次、少等了几天，给仓库点个 ⭐，能让更多开发者找到它。身边有人正被审核被拒的邮件难住？把这个页面发给他。最有价值的贡献是匿名的真实被拒案例和规则勘误，见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

MIT © moastar。"App Store"、"Mac App Store"、"Xcode" 是 Apple Inc. 的商标。
