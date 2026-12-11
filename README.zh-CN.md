# App Store 上架审核工具包（macOS 优先）

**让你的 Mac（和 iOS）App 一次过审。** 一个给 Claude Code、Codex、Cursor 用的 Skill，加上一个零依赖的检查脚本：按 App Store Connect 和 App Review 的视角检查你**打包好的 App**。

[English](README.md) · MIT · 作者 [moastar](https://moastar.com)（[@moastar01](https://x.com/moastar01)）

> 规则依据 **2026-10-16** 版《App 审核指南》和 **2026-12-11** 查阅的 Apple 官方文档，每条规则都附 Apple 原文链接。本项目不保证过审。

## 为什么选它

大多数 App Store Skill 是为 iPhone App 写的，而且只读源码。Mac 开发者踩的坑不一样：沙盒、没开沙盒的 helper、忘了去掉的 Sparkle、商店包用了 Developer ID 签名、隔离属性导致上传失败……这个工具包就是围绕这些坑做的。

- **macOS 是一等公民。** 完整覆盖 2.4.5：主 App **以及每个 helper、登录项、XPC 服务、扩展**的沙盒，开机启动需用户同意，自动更新，许可证密钥，提权 helper，Developer ID 与 Mac App Store 的区别，公证，security-scoped bookmark，菜单栏 App，辅助功能 / 录屏权限。
- **检查真实构建产物，任何系统都能跑。** `preflight.py` 支持 **.app、.xcarchive、.ipa 和 Xcode 工程**。它自己解析 Mach-O 代码签名：内嵌 entitlements、ad-hoc 与 Hardened Runtime 标志、证书类型、架构、SDK 版本、描述文件。所以在 Linux 和 CI 里也能用；在 Mac 上还会额外跑 `codesign --verify` 和隔离属性检查。
- **隐私清单真校验，而不只是"有没有"。** 按 Apple 官方表格校验 5 个 required-reason 类别和 17 个理由代码，标出仅限 SDK 的代码，以及代码里用了却没声明的类别。
- **元数据和截图离线检查。** 关键词按 UTF-8 **字节**计算（一个汉字 3 字节），名称、副标题、URL、价格用语、提及其他平台；Mac 截图尺寸、透明通道、数量。
- **被拒之后：** 按条款逐条的处理手册，以及**中英双语**的回复 / 澄清 / 申诉 / entitlement 说明模板，遵循 Apple 自己关于回复和申诉的建议。
- **中国大陆专章**，全部来自 Apple 页面：个人与组织账号、ICP 备案、游戏版号及其他许可、DSA 交易者身份、税务与银行。
- **精简、诚实。** SKILL.md 不到 100 行，细节文件按需加载。启发式结果会标注，未核实的内容会写"需核实"。零依赖：只用 Python 3.8+ 标准库。

## 与同类项目对比

2026-12-11 根据各项目 README 和文件树核对（[详细说明与来源](docs/comparison.md)）。✓ = 有，— = 未发现，◐ = 部分。

| | 本项目 | [app-store-compliance](https://github.com/mjmirza/app-store-compliance) | [greenlight](https://github.com/RevylAI/greenlight) | [preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | [appstore-review-skill](https://github.com/devsemih/appstore-review-skill) | [apple-app-review-skills](https://github.com/cruisediary/apple-app-review-skills) |
|---|---|---|---|---|---|---|
| Mac App Store（2.4.5）规则 | ✓ 深入 | ◐ 文档 | — | ◐ 清单 | — | — |
| 自带可执行检查器 | ✓ Python 零依赖 | ✓ bash（工程） | ✓ Go | — | ◐ iOS 构建脚本 | — |
| 检查打包好的 **macOS .app / .xcarchive** | ✓ | — | — | — | — | — |
| 不依赖 macOS 从二进制读 entitlements | ✓ | — | — | — | — | — |
| required-reason 代码校验 | ✓ | ? | ? | ◐ 指引 | ? | ◐ 指引 |
| 关键词**字节**限制 / 截图检查 | ✓ | ? | ? | — | ? | — |
| 被拒回复模板 | ✓ 英文 + 中文 | ? | — | ◐ 审核备注 | ✓ 英文 | — |
| 中国大陆（ICP、许可、账号） | ✓ | ◐ 其他商店 | — | ◐ AI 用语 | — | — |
| Google Play | — | ✓ | ✓ | — | ✓ | — |
| 许可证 | MIT | ORA 2.3 | MIT | MIT | MIT | MIT |

如果你也发 Android，可以把本项目和支持 Google Play 的工具一起用。

## 30 秒上手

```bash
git clone https://github.com/OWNER/appstore-review-skill.git
cd appstore-review-skill

./install.sh claude            # Claude Code  -> ~/.claude/skills/appstore-review
./install.sh codex             # Codex        -> ~/.codex/skills/appstore-review（并输出 AGENTS.md 片段）
./install.sh cursor            # Cursor       -> 在你的 App 仓库里运行：.cursor/skills + .cursor/rules
./install.sh agents            # 其他支持 Agent Skills 的工具 -> ~/.agents/skills
```

也可以不安装，直接运行检查脚本：

```bash
python3 skills/appstore-review/scripts/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive --lang zh
python3 skills/appstore-review/scripts/preflight.py path/to/MyApp --lang zh          # 工程目录
python3 skills/appstore-review/scripts/preflight.py --metadata metadata.json --screenshots shots/ --lang zh
```

参数：`--platform macos|ios`、`--lang en|zh`（默认跟随系统语言）、`--format text|md|json`、`--strict`（有警告也算失败，适合 CI）、`--no-source`。

### 输出示例（节选，合成测试 App）

```text
✗ FAIL CFBundleIdentifier 里还有未展开的构建变量：$(PRODUCT_BUNDLE_IDENTIFIER)
         → 打包产物里必须是最终值，检查对应的 Build Setting。
✗ FAIL CFBundleVersion「build-7」不是 1~3 段点分隔整数
         → 改成 42 或 1.0.42 这种格式，每次上传都要递增。
✗ FAIL 没有找到 App 图标声明（CFBundleIconName / CFBundleIconFile）
         → 在 Assets 里添加 AppIcon，并在 target 中设为 App Icon。
...
```

## 对话示例

> **你：** 我的菜单栏 App 准备提交 Mac App Store 了，帮我检查一下。
> **Agent：** *（归档后对 .xcarchive 运行 preflight.py）* 有 3 个阻断问题：登录项 helper 没开沙盒、Sparkle 还在包里、桌面文件夹的权限说明为空。逐条给出修法，并写好审核备注：告诉审核员菜单栏图标在哪、为什么需要 `network.server`。

> **你：** 被 2.4.5(i) 拒了，说"使用了不需要的 entitlements"，怎么办？
> **Agent：** 从归档里列出所有 entitlements，逐个对应到功能，删掉两个没用的，再用 R1 模板写一份带 entitlement 说明表的回复，中英各一份。

> **你：** 我是个人开发者，第一次在中国大陆上架 Mac 应用，要注意什么？
> **Agent：** 按 china-mainland.md 说明个人/组织账号的卖家名、ICP 备案号与简体中文元数据一致、关键词 100 字节、DSA 交易者身份，以及哪些地方需要你自己再核实。

## 目录结构

```text
skills/appstore-review/
  SKILL.md                      入口：何时使用、四步流程、输出格式
  scripts/preflight.py          检查脚本（单文件，仅标准库）
  references/
    submission-workflow.md      首发与更新的完整步骤
    macos.md                    2.4.5、沙盒、entitlements、bookmark、helper、MAS 与 Developer ID
    privacy.md                  权限说明、隐私清单、required-reason 代码、隐私标签、账号
    metadata-and-screenshots.md 字段限制、内容规则、截图规格
    rejections.md               条款 -> 含义 -> 修法 -> 回复
    reply-templates.md          中英回复、entitlement 说明表、申诉
    china-mainland.md           中国大陆：账号、ICP、许可证、DSA、税务银行
    sources.md                  所有 Apple 链接及核对日期
  templates/                    审核备注、检查清单、metadata.json、PrivacyInfo.xcprivacy、entitlements
integrations/                   Cursor 规则、Codex AGENTS.md 片段
tests/                          合成测试数据 + 16 个回归测试
cases/                          匿名真实案例（欢迎投稿）
docs/comparison.md              竞品对比与来源
```

## 检查范围

| 方面 | 检查内容 |
|---|---|
| Info.plist | 必填键、构建产物中未展开的 $(变量)、版本号/构建号格式、分类（macOS）、最低系统、图标、加密声明、Sparkle 键 |
| 权限说明 | 为空/占位/太短、平台不对、开了 entitlement 或用了 API 却没写说明 |
| Entitlements | 沙盒（主 App + 内嵌代码）、get-task-allow、临时例外、files.all、network.server、Hardened Runtime 例外、App Group 格式 |
| 签名 | 是否签名 / ad-hoc、证书类型（Developer ID / 分发 / 开发）、Hardened Runtime 标志、macOS 上 codesign 校验 |
| 二进制 | 架构、平台/SDK/最低系统、iOS 系列上传的 SDK 要求、更新器/提权符号 |
| 描述文件 | App Store / 开发 / Ad Hoc / Developer ID、过期时间、get-task-allow |
| 隐私清单 | 结构、类别、理由代码、仅限 SDK 的代码、追踪域名、未声明类别、无清单的框架 |
| 源码启发式 | 私有框架、写死的用户路径、审核检测开关（2.5.19）、许可证密钥界面、登录项、辅助功能/录屏 API、第三方支付 SDK、账号删除、第三方登录缺少等效选项、Lorem ipsum、提及其他平台 |
| 上传卫生 | com.apple.quarantine 属性（macOS）、1024 图标、icns ic10 |
| 元数据 | 长度（关键词按字节）、缺字段、URL、HTML、价格用语、其他平台、面向中国大陆的 AI 品牌名 |
| 截图 | Mac 尺寸、透明通道、每组 1–10 张 |

局限：启发式可能误报；它不能运行你的 App，不能判断设计和商业模式问题，也看不到 App Store Connect 里的设置。在非 macOS 系统上只解析签名，不做密码学校验。

## 测试

```bash
python3 tests/test_preflight.py      # 在临时目录生成合成 App/工程，16 个测试
python3 tests/make_fixtures.py /tmp/fixtures   # 保留测试数据，手动试用检查脚本
```

测试数据全部从零生成（极小的 Mach-O 文件、手工构造的签名块、假描述文件），不含任何真实 App、证书或账号数据。

## 参与贡献

修改规则需要附 Apple 链接。真实被拒经历请放到 [cases/](cases/README.md)。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

MIT © moastar。与 Apple 无关联。"App Store"、"Mac App Store"、"Xcode" 是 Apple Inc. 的商标。
