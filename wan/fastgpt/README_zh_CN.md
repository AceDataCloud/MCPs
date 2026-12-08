# Ace Data Cloud Wan 视频 for FastGPT

这是 Ace Data Cloud 维护的社区集成。

[English guide](README.md) · [当前价格](https://platform.acedata.cloud/models)

本插件把生成操作与单项／批量任务查询分开。生成只提交一次；之后只查询原 taskId。返回 pending 或工作流显示成功，都不代表媒体文件已完成。

## 模型与参考输入

Wan 2.6 i2v/i2v-flash 使用 image2video 模式并提供首帧图；r2v 使用 image2video 模式和最多三个参考视频 URL。默认的 Wan 3 模型应在带类型的 **Wan 3 reference media** 中提供素材：图片首帧用 `first_frame`，参考视频用 `reference_video`，参考音频用 `reference_audio`。Wan 3 根据 `media` 自动识别模式，不使用 Wan 2.6 的参考素材字段；首尾帧不能与参考素材混用。模型仍可自由输入；请按所选模型使用对应模式、分辨率、时长和参考素材。Wan 2.6 时长为 5、10 或 15 秒。

模型字段的说明列出当前公开模型，支持自由输入精确模型 ID。目录由公开 API 契约生成，每日任务提出源码更新草稿，供审核。


## 从零开始

1. 使用 FastGPT 4.15 或更新版本。在 [FastGPT 插件市场](https://cloud.fastgpt.io/config/tool/marketplace) 搜索 **Ace Data Cloud Wan**，核对作者为 **Ace Data Cloud**。下文的成片与原任务校验适用于 0.2.8 或更新版本。市场仍提供旧版时，系统管理员可安装[作者发行包](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-wan-v0.2.9)。团队安装须由团队管理员或所有者操作，且需要 FastGPT 商业版授权和系统开启团队上传。 [FastGPT 安装文档](https://github.com/labring/FastGPT/blob/main/document/content/plugin/team-installation.mdx)
2. 登录 [Ace Data Cloud 应用管理](https://platform.acedata.cloud/console/applications)，打开 **General Application**，确认 Wan 权限、余额和当期价格。点击下图 **1** 复制密钥，或选择 **2 Manage Keys → Create** 新建 FastGPT 专用密钥。若开启 Allowed APIs，同时允许 /wan/videos and /wan/tasks。在 FastGPT 插件配置的 **Ace Data Cloud API key** 只填令牌本身，不加 Bearer 或引号。

![Ace Data Cloud 的真实应用密钥界面，密钥已遮挡](assets/get-api-key-en.png)

3. 在 **Studio → Create Agent → Workflow** 新建工作流。从 **System Tools** 添加 **Ace Data Cloud Wan / Generate video** 和 **Retrieve task**，激活两个工具并选择已配置的 **System secret**。连接 **Process starts → Generate video → Retrieve task → Basic / Assigned Reply**。生成工具按下表填写，其余留空：

| 字段 | 首次运行值 |
|---|---|
| Model | wan3.0-video |
| Duration | 5 |
| Resolution | 720P |
| Ratio | 16:9 |
| Audio | false |

**Prompt**：A teal cube slowly rotates on a cream tabletop, studio lighting, no text.

4. 查询工具的 **Task ID** 选择 **Variable Reference → Generate video → Task ID**。在 **Assigned Reply** 中用变量选择器插入查询工具的 status、success、taskId、mediaUrls 和 costCredits。选择 **Save Only**，再用 **Run Preview** 执行一次。若结果为 pending，保存 taskId；之后新建 **Process starts → Retrieve task → Basic / Assigned Reply** 工作流，只填同一个 Task ID 查询。重跑生成工作流会再次提交并计费。
5. status=succeeded 且 success=true 后从 mediaUrls 播放成片。API 提供视频 ID 时可读取 videoId，任务已结束但缺视频 URL 时返回 failed 与 `missing_video`。用 taskId 在 Ace Data Cloud 请求记录核对调用与 Credits。

以下 FastGPT 截图展示插件安装，以及**通过 FastGPT 只读查询此前已生成的任务**；并非新发起的 FastGPT 生成。

![FastGPT 插件状态 Normal，系统密钥已配置](assets/fastgpt-installed-configured.png)

![FastGPT 查询此前生成任务的工作流](assets/fastgpt-lookup-workflow.png)

![FastGPT Run Preview 返回此前生成的媒体](assets/fastgpt-lookup-result.png)

多个已有任务可用 **Retrieve tasks** 输入 1–20 个 Task ID，一次只读查询。逐项检查状态；只有全部成功时批次才算成功。此工具不会提交新生成。

如果响应省略了某个请求任务，批量结果保持待完成。响应包含其他任务或重复任务时，会拒绝该响应。请核对原任务 ID 后重新查询。

## 无密钥示例

[examples/generate.json](examples/generate.json) 不含密钥。把真实密钥写入本地 .secrets.local.json，内容为 {"apiKey":"YOUR_OWN_KEY"}，然后运行：

~~~sh
pnpm install
pnpm exec fastgpt-plugin debug . --run --tool generate --input-file examples/generate.json --secrets-file .secrets.local.json
pnpm exec fastgpt-plugin build --entry . --output ./dist
pnpm exec fastgpt-plugin check --entry . --output ./dist
pnpm exec fastgpt-plugin pack --entry . --dist ./dist --output ./out
~~~

若 pending，另建本地 examples/retrieve.local.json，内容为 {"taskId":"返回的任务 ID"}；只运行：

~~~sh
pnpm exec fastgpt-plugin debug . --run --tool retrieveTask --input-file examples/retrieve.local.json --secrets-file .secrets.local.json
~~~

本地密钥文件已由 Git 忽略。401/403 检查密钥、权限与余额；400 核对参数；429 降低并发；超时、5xx 或任务失败先查原任务和请求记录，不要自动重试付费生成。客服只需 taskId 或 traceId，不需要密钥。

插件只向 api.acedata.cloud 发送所选输入和令牌。[隐私说明](PRIVACY.md) · [源码与问题反馈](https://github.com/AceDataCloud/MCPs/issues)。
