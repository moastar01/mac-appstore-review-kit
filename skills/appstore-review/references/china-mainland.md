# 中国大陆开发者专区 / China mainland

本文件用中文写，关键规则都附 Apple 官方链接。没有在 Apple 官方页面上核实过的内容，一律标注「需核实」。法规层面的事情（备案、许可证）以主管部门的现行要求为准，本文不构成法律意见。

## 1. 开发者账号：个人还是组织
来源：https://developer.apple.com/programs/enroll/

| | 个人（Individual） | 组织（Organization） |
|---|---|---|
| 适用 | 个人，或「独资经营者 / 单人企业」（sole proprietor / single person business） | 能与 Apple 签合同的法律实体 |
| App Store 上显示的卖家名 | **你的法定姓名** | 组织的法定名称 |
| 主要材料 | 开启双重认证的 Apple 账户；名字栏填法定姓名（用昵称、公司名会延误审批）；邮箱、电话、地址（不收邮政信箱） | 法定实体名称与状态、**D-U-N-S 编号**、与组织域名一致的工作邮箱、可公开访问且有实际内容的官网、签约权限 |
| 注意 | — | Apple **不接受 DBA、虚构名称、商号（trade name）或分支机构**作为组织名称 |

常见问题：
- **想让商店显示品牌名而不是本名？** Apple 原文：「如果你是个人或独资企业/一人公司，那么你个人的法定姓名将作为供应商列示在 App Store 上」；组织必须是**法人实体**，并且「不接受经营别称 (DBA)、虚构公司、商号或分公司」（[计划注册](https://developer.apple.com/cn/help/account/membership/program-enrollment/)）。所以想显示品牌名，需要先有一个以该名称登记的法人实体（例如有限公司），用它注册组织账号，再把 App 转过去。
- **App 转移**：转移后 App 保留评分、评论，用户继续收到更新，Bundle ID 不变；由转出方的账户持有人发起、接收方账户持有人接受；使用自动续期订阅、TestFlight、App Groups、钥匙串共享等的 App 有额外步骤（[App 转移概览](https://developer.apple.com/help/app-store-connect/transfer-an-app/overview-of-app-transfer)，转移前还要满足其中链接的“转移条件”）。
- **个体工商户算哪一类？** 按上面的 Apple 原文，个体工商户最接近“独资/个人”一类，通常应以个人身份注册、显示法定姓名；个体工商户在中国法律上不是法人（这一点来自中国法律常识，不是 Apple 文件）。最终以 Apple 注册审核结果为准（需核实）。
- **版权字段（Copyright）** 是「拥有权利的个人或实体」，格式「年份 + 名称」。个人账号写品牌名是否会被要求改成本名，需核实。
- 年费金额以 Apple 中国官网结算页为准（本文不写具体数字，以免过期）。

## 2. ICP 备案号与其他许可证
来源：App and compliance information — https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-compliance-information/

Apple 帮助原意（意译）：
- 中国工业和信息化部（MIIT）要求**部分 App** 具备有效的 **ICP 备案号**。
- App Store Connect「App 信息」页里的 **ICP 备案号和元数据，要与你在工信部备案的信息一致**。这个一致性针对**简体中文本地化**；没有配置简体中文时，按主要语言核对。
- 备案号核验保存后，会**显示在 App Store 产品页**上。
- **游戏**须取得国家新闻出版署（NPPA）的**审批号（版号）**；含图书、杂志内容的 App 需要**网络出版许可**；含宗教内容需要**互联网宗教信息服务许可**；含新闻内容需要**互联网新闻信息服务许可**。在中国大陆提供这些内容时，要填写相应信息并上传证明材料。
- 游戏版号的证明材料示例：ISBN 核发单或批复文件、最新营业执照，可附运营方授权协议。

落地清单：
1. 先确认你的 App 是否属于需要 ICP 备案的情况（以工信部和你的备案服务商的现行口径为准，需核实）。
2. **App 名称**：App Store Connect 里简体中文名称与备案信息保持一致，改名时同步办理备案变更。
3. 备案号填在 App Store Connect > App 信息 > 对应区域；没有备案号又要在中国大陆上架时，先确认是否适用豁免或暂不选择中国大陆。
4. 游戏：没有版号不要勾选中国大陆。

## 3. 中国大陆区特有的内容风险
- 审核指南第 5 条：App 必须遵守**所有上架地区**的法律。
- 生成式 AI、深度合成相关功能在中国大陆受当地规定约束；元数据和 App 内提到海外 AI 服务品牌时，上架中国大陆前务必确认合规（具体要求需向主管部门核实，本工具只做提醒）。检查脚本会在 zh-Hans 元数据里提示这类词。
- VPN、直播、新闻、出版、宗教等内容，需要相应许可（见上文 Apple 帮助）。

## 4. 加密与出口合规
- 在 Info.plist 设置 **ITSAppUsesNonExemptEncryption**：只用系统 HTTPS 或豁免加密时一般设 NO；否则设 YES 并在 App Store Connect 回答问题、按要求上传文档。来源：https://developer.apple.com/documentation/bundleresources/information-property-list/itsappusesnonexemptencryption
- 法国：只有在法国上架时才需要法国加密声明。来源：https://developer.apple.com/help/app-store-connect/reference/app-information/export-compliance-documentation-for-encryption/
- 中国大陆是否另有加密申报要求：需核实。

## 5. 协议、税务、银行（付费 App / 内购必做）
- 卖付费 App 或内购前，Account Holder 要在 App Store Connect 签署付费 App 协议并填好税务、银行信息：
  - 协议：https://developer.apple.com/help/app-store-connect/manage-agreements/sign-and-update-agreements/
  - 税务：https://developer.apple.com/help/app-store-connect/manage-tax-information/provide-tax-information/
  - 银行：https://developer.apple.com/help/app-store-connect/manage-banking-information/enter-banking-information/
- 国内银行账户的具体填写要求（如 SWIFT、开户名必须与账号持有人一致等）以 App Store Connect 页面提示为准，需核实。

## 6. 欧盟 DSA 交易者身份（大陆开发者也要处理）
即使不在欧盟上架也要声明交易者状态；在欧盟上架的交易者，其地址、电话、邮箱会经 Apple 核验后**公开显示在产品页**。没有交易者状态的 App 自 2025-02-17 起会从欧盟 App Store 下架。个人开发者若不想公开住址电话，可以考虑暂不在欧盟上架，或认真评估自己是否属于交易者。
来源：https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/

## 7. 中文元数据与截图
- 关键词上限 **100 字节**：一个汉字 3 字节，加逗号约 33 个汉字。脚本按字节检查。
- 简体中文名称与 ICP 备案一致；副标题不写「免费」「限免」等价格词（2.3.7）。
- 不要出现「安卓」「鸿蒙」或其他应用商店名称（2.3.10）。
- 截图文案用中文本地化；Mac 截图尺寸见 metadata-and-screenshots.md。

## 8. 与审核沟通
- Resolution Center 可以用中文回复；对方可能用英文答复。重要说明建议**中英双语**，模板见 reply-templates.md。
- 需要电话沟通时可以在回复里申请，并写上时区（Asia/Shanghai）和首选语言（Apple 会尽量安排，不保证）。
