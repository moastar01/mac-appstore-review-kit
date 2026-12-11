# Reply, appeal and Review Notes templates (English / 简体中文)

Fill the <angle brackets>. Delete what doesn't apply. Keep replies short and numbered; one section per guideline. Attach screenshots or a short screen recording when a flow is hard to find. The user sends these; an assistant only drafts them.

---

## R1 - Fixed and resubmitted / 已修复并重新提交

**English**
```text
Hello App Review Team,

Thank you for the review. We have addressed the issues in build <version> (<build>):

Guideline <x.y.z> - <short title>
- Issue: <one sentence, in Apple's terms>
- Change: <what we changed, where in the app>
- How to verify: <steps: open X > click Y > ...>

<repeat per guideline>

We have also updated the Review Notes accordingly. Please let us know if anything else is needed.

Best regards,
<name>
```

**中文**
```text
您好，App Review 团队：

感谢审核。我们已在版本 <版本号>（<构建号>）中处理了以下问题：

审核指南 <x.y.z>：<简要标题>
- 问题：<一句话复述>
- 修改：<改了什么，在 App 哪个位置>
- 验证方式：<步骤：打开 X > 点击 Y > ……>

<每条指南各写一段>

审核备注已同步更新。如需其他信息，请随时告知。

此致
<署名>
```

---

## R2 - Clarification (reviewer misunderstood) / 澄清说明

**English**
```text
Hello,

Thank you for your feedback regarding Guideline <x.y.z>. We would like to clarify how the app works, as we believe <feature> may not have been visible during review.

1. <What the feature does and why the user needs it>
2. How to reach it: <steps>. A screen recording is attached.
3. <Why it complies, quoting the relevant requirement in one sentence>

If the concern is different from the above, could you tell us which part of the app or metadata it refers to? We are happy to change it.

Best regards,
<name>
```

**中文**
```text
您好：

感谢您关于审核指南 <x.y.z> 的反馈。我们想补充说明 App 的工作方式，审核时 <功能> 可能没有被看到。

1. <功能是做什么的、用户为什么需要>
2. 进入方式：<步骤>。已附上录屏。
3. <为什么符合要求，用一句话对应指南原文>

如果您的顾虑不是上述内容，能否告知具体指的是 App 或元数据的哪一部分？我们愿意修改。

此致
<署名>
```

---

## R3 - Information requested / 回答审核提问

```text
Hello,

Here are the answers to your questions:

1. <Question 1 restated> - <answer>
2. <Question 2 restated> - <answer>

Demo account: <user> / <password> (valid until <date>), backend available 24/7 during review.

Best regards,
<name>
```

```text
您好：

以下是对您问题的回复：

1. <问题 1> —— <回答>
2. <问题 2> —— <回答>

演示账号：<账号> / <密码>（有效期至 <日期>），审核期间服务端 24 小时可用。

此致
<署名>
```

---

## R4 - Entitlement justification table (macOS) / 权限说明表

Paste into the reply or into Review Notes.

```text
Entitlement | Feature that uses it | How to trigger it
com.apple.security.files.user-selected.read-write | Open and save documents | File > Open...
com.apple.security.network.server | <e.g. receive files from the user's own devices on the local network> | <steps>
com.apple.security.automation.apple-events | <e.g. reveal exported files in Finder> | <steps>
```

```text
权限 | 使用该权限的功能 | 触发方式
com.apple.security.files.user-selected.read-write | 打开和保存文档 | 文件 > 打开…
com.apple.security.network.server | <例如：接收用户自己设备通过局域网发送的文件> | <步骤>
```

---

## A1 - Appeal to the App Review Board / 向 App Review Board 申诉

Use only after replying in App Store Connect. Form: https://developer.apple.com/help/app-review/after-submitting-for-review/appeal-to-the-app-review-board/ (links to "Submit an appeal"). One appeal per app; cover all cited guidelines.

```text
App: <name> (Apple ID <number>), version <x.y.z>, submission <id/date>
Rejected under: Guideline <x.y.z>[, <x.y.z>]

Guideline <x.y.z>: "<quote the relevant sentence>"
- How the app complies: <point by point>
- Evidence: <screenshots / recording / Review Notes section>

We replied in App Store Connect on <date> with the above clarification; the rejection was maintained. We respectfully ask the Board to review the decision.
```

```text
App：<名称>（Apple ID <编号>），版本 <x.y.z>，提交 <日期>
被拒依据：审核指南 <x.y.z>

指南 <x.y.z> 原文：「<引用相关句子>」
- 符合方式：<逐条说明>
- 证据：<截图 / 录屏 / 审核备注位置>

我们已于 <日期> 在 App Store Connect 回复上述说明，但拒绝结论未变，恳请审核委员会复核。
```

---

## N1 - Review Notes / 审核备注
Full template: `../templates/review-notes.md`.
