<p align="center">[English](README.md) | **简体中文** | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)</p>

# App Store 上架审核工具包（Mac 优先）

<p align="center"><img src="assets/demo.zh-CN.gif" alt="终端录屏：preflight.py 把示例 Mac App 的问题用红色 FAIL 列出并给出修改建议；explain.py 读懂一封被拒信，指出对应条款、下一步该做什么，并写好回复草稿" width="900"></p>
<p align="center"><sub>全部是本仓库脚本在示例数据上的真实输出，约 17 秒。GIF 不动？<a href="assets/demo.zh-CN.mp4">看 MP4 版</a>。想重录：<code>assets/demo/record.sh</code>。</sub></p>

**这是什么：** 一个给 Claude Code、Codex、Cursor 用的 Skill，外加两个小脚本，在你提交之前，按 App Review 的标准把 Mac / iOS App 先查一遍。
**能帮你什么：** 找出最容易被拒的问题（沙盒、权限、签名、隐私、商店文案），把看不懂的被拒邮件翻成大白话，再替你写好中英文回复。
**一行安装：** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`，然后对 AI 说一句「帮我检查这个 App 能不能过审」。

[English](README.md) · MIT 开源 · 作者 [moastar](https://moastar.com)（[@moastar01](https://x.com/moastar01)）· 规则对照 **2026-10-16** 版《App 审核指南》· 与 Apple 无关，不保证一定过审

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

## 上手

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # 一次装好 Claude Code、Codex 和 ~/.agents
# 只装一个：./install.sh claude | codex | agents | cursor <App 仓库路径> | ci <App 仓库路径>
```

装好后，在 AI 工具里打开你的 App 项目，直接说：

- 「我要提交 Mac App Store 了，帮我检查一下。」
- 「被拒了，这是苹果发来的内容，怎么办？」（把邮件内容贴进去）
- 「帮我写这一版的审核备注。」

AI 会自己找到最新的归档包、跑检查、在项目里改能改的地方，再告诉你 App Store Connect 里哪些地方要你动手。

想自己跑脚本也行：

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive --lang zh
python3 $S/preflight.py 你的工程目录 --lang zh
python3 $S/preflight.py MyApp.app --top 5 --lang zh   # 只看最严重的 5 条
python3 $S/preflight.py --metadata metadata.json --screenshots 截图目录 --lang zh
pbpaste | python3 $S/explain.py - --lang zh     # 解读剪贴板里的被拒内容
python3 $S/explain.py --rule 2.4.5 --lang zh    # 查某一条审核指南是什么意思
python3 $S/explain.py --search 沙盒 --lang zh    # 按关键词搜规则
```

## 真实输出

下面是 `tests/` 里合成测试 App 的实际运行结果（有删节）：

```text
$ python3 preflight.py BadMac.app --lang zh
App Store 上架预检  BadMac.app  [macos]

✗ FAIL CFBundleIdentifier 里还有未展开的构建变量：$(PRODUCT_BUNDLE_IDENTIFIER)
         → 打包产物里必须是最终值，检查对应的 Build Setting。
✗ FAIL 检测到 Sparkle 或自带更新机制（Info.plist SUFeedURL/SUPublicEDKey） [2.4.5(vii)]
         → Mac App Store 应用只能通过商店更新（2.4.5(vii)），把更新框架从商店版 target 移除。
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5
✗ FAIL 签名身份看起来是：Developer ID Application
         → Developer ID 用于商店外分发（配合公证）。上架请通过 App Store Connect / Mac App Distribution 导出。
✗ FAIL 未开启 App Sandbox（com.apple.security.app-sandbox） [2.4.5(i)]
         → Mac App Store 应用必须开启沙盒（审核指南 2.4.5(i)）。在 Signing & Capabilities 添加 App Sandbox。
         ↗ https://developer.apple.com/documentation/security/app-sandbox
...
结果：FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
通过检查不代表一定过审，App Review 还会人工判断。
```

```text
$ python3 explain.py rejection.txt --lang zh --app "Demo Notes" --app-version "1.2.0 (42)"
== 被拒内容解读 ==
类型：二进制被拒
下一步：二进制被拒：需要修改 App，上传构建号更高的新构建，在 App Store Connect 回复后重新提交。

1. [2.4.5(vii)] 自带更新机制（Sparkle 等）
   可信度：高（消息中明确写了 Guideline 2.4.5(vii)；命中：update, Sparkle, check for updates, update mechanism）
   含义：Mac App Store 的 App 只能通过 Mac App Store 更新，不能带 Sparkle 或自制更新器、更新提示或下载链接。
   怎么查：查找 Sparkle.framework、SUFeedURL、“检查更新”菜单或下载链接。
   怎么改：在 App Store target 中排除更新器（独立 target 或编译开关），删除菜单项和 Info.plist 键。
   ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5

== 回复草稿（英文，建议提交这一版） ==
Hello App Review Team,
...
== 回复草稿（中文，方便你核对内容） ==
您好，App Review 团队：

感谢审核 Demo Notes。我们已在 1.2.0 (42) 中处理了以下问题：

审核指南 2.4.5(vii)：自带更新机制（Sparkle 等）
- 修改：<写清你实际改了什么、在哪里>
- 验证方式：<步骤：打开 X > 点击 Y>
...
```

## 和同类项目比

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

- **我不懂 Xcode 的细节，能用吗？** 能。直接问 AI，Skill 会告诉它去哪找、跑什么。
- **代码会被上传吗？** 不会。脚本只读本地文件、输出报告。
- **检查通过就一定能过审吗？** 不一定。审核员还会看设计、商业模式和实际行为。这个工具帮你避开那些本可以避免的被拒。
- **规则从哪来？** Apple《App 审核指南》和开发者文档，用自己的话转述，每条都附原文链接。没核实的地方标「需核实」。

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

## 参与贡献

**维护者提示：** 想让仓库被分享时显示封面图，请在 GitHub 打开仓库 →「Settings」→「General」→「Social preview」→「Edit」→「Upload an image…」，选择 `assets/social-preview.png`（1280×640）。

改规则要附 Apple 链接。真实被拒经历欢迎放到 [cases/](cases/README.md)。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

MIT © moastar。"App Store"、"Mac App Store"、"Xcode" 是 Apple Inc. 的商标。
