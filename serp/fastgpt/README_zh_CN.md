# Google Search for FastGPT

在工作流里搜索 Google，直接使用返回的标题、摘要和链接。

[English](https://github.com/AceDataCloud/MCPs/blob/main/serp/fastgpt/README.md) · [服务与价格](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## 安装插件

1. 在 FastGPT 的 **工作台 → 系统工具 → + 安装工具 → 从插件市场安装** 中，搜索 **Ace Data Cloud 谷歌搜索**（`acedataGoogleSearch`），核对作者为 **Ace Data Cloud** 后选择安装。[打开插件市场](https://cloud.fastgpt.io/config/tool/marketplace)
2. 团队安装需要商业版授权、系统管理员开启“允许团队上传插件”，并由团队管理员或所有者操作。也可请系统管理员统一安装。手动安装时，从[作者发行页](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-serp-v0.1.7)下载 `.pkg` 和 `SHA256SUMS`，在安装菜单选择“从本地安装”，上传后确认导入。[FastGPT 安装说明](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## 获取密钥并连接

1. 登录 [Ace Data Cloud 应用管理](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)，打开 **General Application（通用应用）**。确认已开通 [Google Search 服务](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。
2. 点击图中 **①** 复制通用应用的 API 密钥，或在 **② Manage Keys** 复制已有密钥。若启用 **Allowed APIs**，本例需要 `/serp/google`。

![在 Ace 应用页复制已有密钥或打开密钥管理](assets/get-api-key-en.png)

3. 打开已安装的插件，在 **Ace Data Cloud API key** 中粘贴密钥原值并保存。无需 `Bearer` 前缀。团队安装和系统安装分别保存密钥。

## 运行第一个工作流

在 **Studio → Create Agent → Workflow** 新建工作流。从 **System Tools** 添加 **Ace Data Cloud Google Search**，激活工具并选择已配置的 **System secret**，连接 **Process starts → Ace Data Cloud Google Search → Basic / Assigned Reply**。工具参数：Query 为 site:fastgpt.io plugin development，Search type 为 search，Results to show 为 3，Page 为 1，其余留空。在 **Assigned Reply** 中用变量选择器插入工具的 items、returnedCount、costCredits 与 traceId。选择 **Save Only**，再用 **Run Preview** 执行一次。
打开 items 中的链接；网页结果包括标题、URL 和摘要。到 Ace Data Cloud 控制台核对这次请求与 Credits 扣费。部分搜索类型的 API 可能返回多于请求数量的条目，插件最多展示 Results to show 条，并单独给出 API 实际返回数量。

以下截图展示插件安装，以及 **FastGPT Run Preview 中一次新调用**的结果。

0.1.4 起，地图与地点分别读取对应结果。图片同时保留原图 URL、缩略图和像素尺寸，新闻保留公开日期，视频保留时长。网页搜索可另外返回 `answerBox`、`knowledgeGraph` 和 `relatedSearches`。

![FastGPT 插件状态 Normal，系统密钥已配置](assets/fastgpt-installed-configured.png)

![FastGPT 新调用及其结果](assets/fastgpt-host-result.png)

**可选 — 独立集成密钥：** 完成第一个工作流后，可在 **Manage Keys → Create** 创建可独立撤销的密钥，并核对有效期、用量限制及允许的 API。参见 [详细密钥指南](https://platform.acedata.cloud/documents/platform-credential-create?lang=zh-CN&utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。

## 本地调试

[examples/search.json](https://github.com/AceDataCloud/MCPs/blob/main/serp/fastgpt/examples/search.json) 不含密钥。将真实密钥写入本地 .secrets.local.json，内容为 {"apiKey":"YOUR_OWN_KEY"}，然后运行：

~~~sh
pnpm install --frozen-lockfile
pnpm exec fastgpt-plugin debug . --run --input-file examples/search.json --secrets-file .secrets.local.json
pnpm exec fastgpt-plugin build --entry . --output ./dist
pnpm exec fastgpt-plugin check --entry . --output ./dist
pnpm exec fastgpt-plugin pack --entry . --dist ./dist --output ./out
~~~

密钥文件已由 Git 忽略。不要提交或截图。Search type 也可选择 images、news、maps、places、videos。图片结果请用 imageUrl 的原图，不要用小缩略图；Image size 只用于图片搜索，Time range 只用于网页和新闻。国家、语言是可选的本地化参数。每次调用都会单独计费。

## 解析目标链接

需要目标网页地址时，开启 **Resolve links**（JSON 输入为 `resolveLinks: true`），插件会发送公开 API 参数 `resolve_links`。默认关闭。API 并行解析结果 `link` 中的 Google 跳转链接，每页最多等待 2 秒；超时或无法解析的条目保留原链接。插件在 `items[].url` 保留这些地址；引用结论前仍需打开原网页核对内容。参见 [Google SERP API 指南](https://platform.acedata.cloud/documents/serp-google?lang=zh-CN&utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。

## 常见问题

| 情况 | 处理 |
|---|---|
| 401 / 403 | 检查密钥有效期、服务权限、Allowed APIs 和余额。 |
| 400 | 检查查询词、类型、分页与类型专属筛选参数。 |
| 无结果 | 改用更宽的查询词或地区/语言。 |
| 429 | 等待并降低并发。 |
| 超时 / 5xx | 先查原请求记录再重试不确定的付费搜索；只给客服 traceId，不给密钥。 |

插件仅向 api.acedata.cloud 发送所选查询、筛选参数和令牌。费用以[当前服务价格](https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)为准。[隐私说明](https://github.com/AceDataCloud/MCPs/blob/main/serp/fastgpt/PRIVACY.md) · [源码与问题反馈](https://github.com/AceDataCloud/MCPs/issues)。
