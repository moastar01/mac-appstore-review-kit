---
layout: page
title: "Mac App Store 上架审核工具包：App Store 审核被拒怎么办"
description: "开源的 App Store 上架避坑 Skill，适用于 Claude Code、Codex、Cursor：提交前预检 Mac / iOS App，读懂审核被拒邮件，覆盖 2.1、4.3、5.1.1、沙盒、公证、隐私清单 ITMS-91053。"
permalink: /zh/
lang: zh-CN
---

# Mac App Store 上架审核工具包

**提交前先查一遍，避开 App Store 审核被拒。** 开源（MIT）的上架避坑 Skill + 预检脚本，适用于 **Claude Code、Codex、Cursor**：按《App 审核指南》检查你的 Mac / iOS App，被拒后帮你读懂审核邮件、写好回复草稿。Mac 上架优先（沙盒、Hardened Runtime、2.4.5），也支持 iOS。全部本地运行，只需 Python 3.8+。

## 能解决什么问题

- **App Store 审核被拒**：把被拒邮件或 ITMS 上传报错对应到具体条款（2.1 App 完整性、4.3 重复应用 / 垃圾应用、5.1.1 隐私等），给出修改办法和中英文回复草稿。
- **Mac 上架避坑**：沙盒（含辅助进程、登录项）、权限、签名、Hardened Runtime、Sparkle 更新器、License 序列号、开机自启。
- **隐私清单**（PrivacyInfo.xcprivacy）和必须声明理由的 API，对应 ITMS-91053「缺少 API 声明」。
- **公证与 Developer ID**：Mac App Store 和官网分发两条渠道的区别。
- **商店文案和截图**：关键词按 UTF-8 字节数算，Mac 截图尺寸，是否提到其他平台。
- **中国大陆上架**：ICP 备案号、账号类型、简体中文元数据的注意事项。

## 一行安装

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit && ./install.sh all
```

然后对 AI 说：「帮我检查这个 App 能不能过审」，或把被拒邮件贴给它。完整中文说明见 [GitHub 上的简体中文 README](https://github.com/moastar01/mac-appstore-review-kit/blob/main/README.zh-CN.md)。

## 英文指南

- [Guideline 2.1 App Completeness](guideline-2-1.md)
- [Guideline 4.3 Spam](guideline-4-3.md)
- [隐私清单与 ITMS-91053](privacy-manifest-itms-91053.md)
- [Mac 沙盒与 Hardened Runtime](mac-sandbox-hardened-runtime.md)
- [公证、Developer ID 与 Mac App Store](notarization-developer-id-vs-mac-app-store.md)
- [怎么回复 App Review](how-to-reply-to-app-review.md)

与 Apple 无关，通过检查不代表一定过审。
