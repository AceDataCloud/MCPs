# HappyHorse for FastGPT

使用文本或参考图生成视频，也可以编辑已有视频。

[English](https://github.com/AceDataCloud/MCPs/blob/main/happyhorse/fastgpt/README.md) · [服务与价格](https://platform.acedata.cloud/services/9cd79226-f638-4979-9573-212328a65a31?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## 安装插件

1. 在 FastGPT 的 **工作台 → 系统工具 → + 安装工具 → 从插件市场安装** 中，搜索 **HappyHorse 视频 · Ace Data Cloud**（`acedataHappyHorse`），核对作者为 **Ace Data Cloud** 后选择安装。[打开插件市场](https://cloud.fastgpt.io/config/tool/marketplace)
2. 团队安装需要商业版授权、系统管理员开启“允许团队上传插件”，并由团队管理员或所有者操作。也可请系统管理员统一安装。手动安装时，从[作者发行页](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-happyhorse-v0.2.11)下载 `.pkg` 和 `SHA256SUMS`，在安装菜单选择“从本地安装”，上传后确认导入。[FastGPT 安装说明](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## 获取密钥并连接

1. 登录 [Ace Data Cloud 应用管理](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)，打开 **General Application（通用应用）**。确认已开通 [HappyHorse 服务](https://platform.acedata.cloud/services/9cd79226-f638-4979-9573-212328a65a31?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。
2. 点击图中 **①** 复制应用密钥，或在 **② Manage Keys → Create** 创建专用密钥。若启用 **Allowed APIs**，本例需要 `/happyhorse/videos`, `/happyhorse/tasks`。

![在 Ace 应用页复制已有密钥或打开密钥管理](assets/get-api-key-en.png)

3. 打开已安装的插件，在 **Ace Data Cloud API key** 中粘贴密钥原值并保存。无需 `Bearer` 前缀。团队安装和系统安装分别保存密钥。

## 运行第一个工作流

在 **Studio → Create Agent → Workflow** 新建工作流。从 **System Tools** 添加 **HappyHorse by Ace Data Cloud / Generate HappyHorse video** 和 **Retrieve HappyHorse task**，激活两个工具并选择已配置的 **System secret**。连接 **Process starts → Generate HappyHorse video → Retrieve HappyHorse task → Basic / Assigned Reply**。生成工具按下表填写，其余留空：

| 字段 | 首次运行值 |
|---|---|
| Model | happyhorse-1.1-t2v |
| Resolution | 720P |
| Ratio | 16:9 |
| Duration | 3 |
| Watermark | false |

**Prompt**：A teal ceramic cube on a cream table, camera slowly moves around it, simple studio lighting, no text.

查询工具的 **Task ID** 选择 **Variable Reference → Generate HappyHorse video → Task ID**。在 **Assigned Reply** 中用变量选择器插入查询工具的 status、success、taskId、mediaUrls 和 costCredits。选择 **Save Only**，再用 **Run Preview** 执行一次。若结果为 pending，保存 taskId；之后新建 **Process starts → Retrieve HappyHorse task → Basic / Assigned Reply** 工作流，只填同一个 Task ID 查询。重跑生成工作流会再次提交并计费。
status=succeeded 且 success=true 后打开 mediaUrls。用 taskId 在 Ace Data Cloud 请求记录核对调用与 Credits；实际套餐换算与价格以当期为准。

以下 FastGPT 截图展示插件安装，以及**通过 FastGPT 只读查询此前已生成的任务**；并非新发起的 FastGPT 生成。

![FastGPT 插件状态 Normal，系统密钥已配置](assets/fastgpt-installed-configured.png)

![FastGPT 查询此前生成任务的工作流](assets/fastgpt-lookup-workflow.png)

![FastGPT Run Preview 返回此前生成的媒体](assets/fastgpt-lookup-result.png)

多个已有任务可用 **Retrieve HappyHorse tasks** 输入 1–20 个 Task ID，一次只读查询。逐项检查状态；只有全部成功时批次才算成功。此工具不会提交新生成。

如果有请求的任务未返回，或返回的任务 ID 无法对应，批量结果会保持待完成。请核对已有任务 ID，不要重新提交生成。

## 模型与参考输入

模式与模型需对应：generate（t2v）、image_to_video（i2v，需首帧图）、reference_to_video（r2v，需 1–9 张参考图）、video_edit（需已有视频，可加 0–5 张参考图）。视频编辑是独立计费提交，费用按输入与输出视频时长合计。

模型字段的说明列出当前公开模型，同时保留精确模型 ID 自由输入。留空时，generate 使用 `happyhorse-1.1-t2v`；其他模式使用该模式的服务默认模型。显式填写的模型 ID 会保留。目录由公开 API 合同生成，每日任务仅提出源码草稿更新，不自动发布包或运行生成；审核与发布单独进行。已有工具 ID、文生默认值和任务查询行为保持兼容。本次更新没有执行付费模型调用。

## 本地调试

[examples/generate.json](https://github.com/AceDataCloud/MCPs/blob/main/happyhorse/fastgpt/examples/generate.json) 不含密钥。把真实密钥写入本地 .secrets.local.json，内容为 {"apiKey":"YOUR_OWN_KEY"}，然后运行：

~~~sh
pnpm install --frozen-lockfile
pnpm exec fastgpt-plugin debug . --run --tool generate --input-file examples/generate.json --secrets-file .secrets.local.json
pnpm exec fastgpt-plugin build --entry . --output ./dist
pnpm exec fastgpt-plugin check --entry . --output ./dist
pnpm exec fastgpt-plugin pack --entry . --dist ./dist --output ./out
~~~

若 pending，另建本地 examples/retrieve.local.json，内容为 {"taskId":"返回的任务 ID"}；只运行：

~~~sh
pnpm exec fastgpt-plugin debug . --run --tool retrieveTask --input-file examples/retrieve.local.json --secrets-file .secrets.local.json
~~~

本地密钥文件已由 Git 忽略。

## 常见问题

401/403 检查密钥、权限与余额；400 核对参数；429 降低并发；超时、5xx 或任务失败先查原任务和请求记录，不要自动重试付费生成。客服只需 taskId 或 traceId，不需要密钥。

插件只向 api.acedata.cloud 发送所选输入和令牌。[隐私说明](https://github.com/AceDataCloud/MCPs/blob/main/happyhorse/fastgpt/PRIVACY.md) · [源码与问题反馈](https://github.com/AceDataCloud/MCPs/issues)。

## 截图范围

FastGPT 截图为 2026-10-09 的自建 4.15.8 实例，显示旧名称和 0.1.0 插件，不能证明当前版本的市场安装或真实调用。
