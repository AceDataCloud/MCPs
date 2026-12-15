# Wan for FastGPT

根据提示词生成 Wan 视频，并在工作流中取回成片。

[English](https://github.com/AceDataCloud/MCPs/blob/main/wan/fastgpt/README.md) · [服务与价格](https://platform.acedata.cloud/services/f35a16da-726b-425f-96ba-bec7436cfc23?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## 安装插件

1. 在 FastGPT 的 **工作台 → 系统工具 → + 安装工具 → 从插件市场安装** 中，搜索 **Ace Data Cloud Wan 视频**（`acedataWan`），核对作者为 **Ace Data Cloud** 后选择安装。[打开插件市场](https://cloud.fastgpt.io/config/tool/marketplace)
2. 团队安装需要商业版授权、系统管理员开启“允许团队上传插件”，并由团队管理员或所有者操作。也可请系统管理员统一安装。手动安装时，从[作者发行页](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-wan-v0.2.12)下载 `.pkg` 和 `SHA256SUMS`，在安装菜单选择“从本地安装”，上传后确认导入。[FastGPT 安装说明](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## 获取密钥并连接

1. 登录 [Ace Data Cloud 应用管理](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)，打开 **General Application（通用应用）**。确认已开通 [Wan 服务](https://platform.acedata.cloud/services/f35a16da-726b-425f-96ba-bec7436cfc23?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。
2. 点击图中 **①** 复制应用密钥，或在 **② Manage Keys → Create** 创建专用密钥。若启用 **Allowed APIs**，本例需要 `/wan/videos`, `/wan/tasks`。

![在 Ace 应用页复制已有密钥或打开密钥管理](assets/get-api-key-en.png)

3. 打开已安装的插件，在 **Ace Data Cloud API key** 中粘贴密钥原值并保存。无需 `Bearer` 前缀。团队安装和系统安装分别保存密钥。

## 运行第一个工作流

在 **Studio → Create Agent → Workflow** 新建工作流。从 **System Tools** 添加 **Ace Data Cloud Wan / Generate video** 和 **Retrieve task**，激活两个工具并选择已配置的 **System secret**。连接 **Process starts → Generate video → Retrieve task → Basic / Assigned Reply**。生成工具按下表填写，其余留空：

| 字段 | 首次运行值 |
|---|---|
| Model | wan3.0-video |
| Duration | 5 |
| Resolution | 720P |
| Ratio | 16:9 |
| Audio | false |

**Prompt**：A teal cube slowly rotates on a cream tabletop, studio lighting, no text.

查询工具的 **Task ID** 选择 **Variable Reference → Generate video → Task ID**。在 **Assigned Reply** 中用变量选择器插入查询工具的 status、success、taskId、mediaUrls 和 costCredits。选择 **Save Only**，再用 **Run Preview** 执行一次。若结果为 pending，保存 taskId；之后新建 **Process starts → Retrieve task → Basic / Assigned Reply** 工作流，只填同一个 Task ID 查询。重跑生成工作流会再次提交并计费。
status=succeeded 且 success=true 后从 mediaUrls 播放成片。API 提供视频 ID 时可读取 videoId，任务已结束但缺视频 URL 时返回 failed 与 `missing_video`。用 taskId 在 Ace Data Cloud 请求记录核对调用与 Credits。

以下 FastGPT 截图展示插件安装，以及**通过 FastGPT 只读查询此前已生成的任务**；并非新发起的 FastGPT 生成。

![FastGPT 插件状态 Normal，系统密钥已配置](assets/fastgpt-installed-configured.png)

![FastGPT 查询此前生成任务的工作流](assets/fastgpt-lookup-workflow.png)

![FastGPT Run Preview 返回此前生成的媒体](assets/fastgpt-lookup-result.png)

多个已有任务可用 **Retrieve tasks** 输入 1–20 个 Task ID，一次只读查询。逐项检查状态；只有全部成功时批次才算成功。此工具不会提交新生成。

如果响应省略了某个请求任务，批量结果保持待完成。响应包含其他任务或重复任务时，会拒绝该响应。请核对原任务 ID 后重新查询。

## 模型与参考输入

Wan 2.6 i2v/i2v-flash 使用 image2video 模式并提供首帧图；r2v 使用 image2video 模式和最多三个参考视频 URL。默认的 Wan 3 模型应在带类型的 **Typed media** 中提供素材：图片首帧用 `first_frame`，参考视频用 `reference_video`，参考音频用 `reference_audio`。Wan 3 根据 `media` 自动识别模式，不使用 Wan 2.6 的参考素材字段；首尾帧不能与参考素材混用。模型仍可自由输入；请按所选模型使用对应模式、分辨率、时长和参考素材。Wan 2.6 时长为 5、10 或 15 秒。

使用 Wan 2.7 或 Wan 2.6 参考视频 Flash 时，填写精确模型 ID，分辨率选择 720P 或 1080P。通过 **Typed media** 提供帧、续写片段、参考或待编辑视频，不使用旧版 Mode 字段。各型号要求参见 [Wan 视频指南](https://platform.acedata.cloud/documents/wan-videos?lang=zh-cn)。`wan2.7-videoedit` 需要一个 `video` 素材；时长留空或设为 `0` 保留原长，在 **Wan 2.7 edit audio** 中选择 `origin` 保留原声。

模型字段的说明列出当前公开模型，支持自由输入精确模型 ID。目录由公开 API 契约生成，每日任务提出源码更新草稿，供审核。

## 本地调试

[examples/generate.json](https://github.com/AceDataCloud/MCPs/blob/main/wan/fastgpt/examples/generate.json) 使用 `wan2.7-t2v`（需要插件 v0.2.13 或更新版本），不含密钥。把真实密钥写入本地 .secrets.local.json，内容为 {"apiKey":"YOUR_OWN_KEY"}，然后运行：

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

插件只向 api.acedata.cloud 发送所选输入和令牌。[隐私说明](https://github.com/AceDataCloud/MCPs/blob/main/wan/fastgpt/PRIVACY.md) · [源码与问题反馈](https://github.com/AceDataCloud/MCPs/issues)。
