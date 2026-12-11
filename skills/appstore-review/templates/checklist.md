# Pre-submission checklist / 提交前清单

Run `python3 scripts/preflight.py <archive> --metadata metadata.json --screenshots shots/` first; this list covers what it cannot see.

## Build / 构建
- [ ] Archive from Release, exported for App Store Connect / 用 Release 归档并按 App Store Connect 导出
- [ ] Checker: 0 FAIL on the archive / 归档检查 0 个 FAIL
- [ ] Tested on the current macOS (and the minimum you declare), clean user account / 在当前系统和最低系统、全新用户下测过
- [ ] No debug menus, test servers, Lorem ipsum / 无调试菜单、测试服务器、占位文字

## macOS
- [ ] Sandbox on for app + helpers + extensions / 主程序、helper、扩展都开沙盒
- [ ] Every entitlement maps to a visible feature (R4 table in Review Notes) / 每个权限都对应可见功能
- [ ] Launch at login is opt-in, default off / 开机启动默认关闭、用户主动开启
- [ ] No updater, no license-key UI, no privileged helper in this build / 商店版无更新框架、无激活码、无提权 helper
- [ ] Quit really quits (or the user agreed to background running) / 退出即退出，或用户同意后台运行
- [ ] Menu bar app: Review Notes say where the icon is / 菜单栏应用在备注里说明图标位置

## Privacy / 隐私
- [ ] Purpose strings specific and localized / 用途说明具体且已本地化
- [ ] Privacy manifest matches code and SDKs / 隐私清单与代码和 SDK 一致
- [ ] Privacy label matches manifest and policy / 隐私标签与清单、隐私政策一致
- [ ] Privacy policy link in app and in App Store Connect / App 内和后台都有隐私政策链接
- [ ] Account deletion in app if accounts exist / 有账号就要能在 App 内注销

## Money / 收费
- [ ] Digital unlocks via In-App Purchase; Restore Purchases works / 数字内容用内购，恢复购买可用
- [ ] Subscription terms, price, period visible; Terms + Privacy links / 订阅价格周期清晰，附条款和隐私链接
- [ ] Paid Apps agreement, tax, banking done / 付费协议、税务、银行已完成

## Metadata / 元数据
- [ ] Screenshots from the shipping build, correct sizes, no alpha / 截图来自上架版本、尺寸正确、无透明
- [ ] No prices, other platforms or competitor names / 不写价格、其他平台和竞品名
- [ ] Support URL shows real contact info / 支持链接有真实联系方式
- [ ] What's New specific (updates) / 更新说明具体
- [ ] China mainland: ICP filing / licences match, or China not selected / 中国大陆：备案或许可齐全，否则不勾选

## Review info / 审核信息
- [ ] Demo account or "no account needed" / 演示账号或注明无需账号
- [ ] Review Notes from templates/review-notes.md / 已按模板写审核备注
- [ ] Reachable contact during review / 审核期间联系方式可用
