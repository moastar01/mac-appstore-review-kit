# Review Notes template / 审核备注模板

Paste into App Store Connect > App Review Information > Notes. Keep it under one screen. English is safest; add Chinese if useful. Delete sections that don't apply.

```text
WHAT THE APP DOES
<App name> is a <one-line description> for Mac. Core flow: <1-2 sentences>.

HOW TO TEST (about <N> minutes)
1. Launch the app. <Where it appears: window / menu bar icon that looks like ...>
2. <Step to reach core feature 1>
3. <Step to reach core feature 2>
Sample files: <how to get them, or "any PDF/PNG works">.

ACCOUNT
<No account needed.> / Demo account: <user> / <password>. Backend is up during review.

PERMISSIONS AND ENTITLEMENTS (asked only when the feature is used)
- <Permission/entitlement>: used by <feature>. Trigger: <steps>. If declined: <what still works>.
- Launch at login: off by default; user can enable it in Settings > General.

IN-APP PURCHASES
<Product names and what they unlock. Restore purchases: Settings > ...>

DATA
<What is stored, where (local only / server), how to delete it.>

WHAT'S NEW IN THIS VERSION (updates)
- <Specific change 1>
- <Specific change 2>

CONTACT
<email>, time zone <Asia/Shanghai>. A screen recording is available at <link> if helpful.
```

中文要点（可附在英文后面）：
- 一句话说明 App 用途和核心流程
- 测试步骤编号、预计耗时、示例文件来源
- 每个权限 / 权限条目对应哪个功能、如何触发、拒绝后还能用什么
- 开机启动默认关闭
- 内购内容与恢复购买入口
- 数据存在哪里、如何删除
