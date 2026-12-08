# GPT Image for FastGPT

生成或编辑图片，把成品图片链接传给后续节点。

[English](https://github.com/AceDataCloud/MCPs/blob/main/openai/fastgpt/README.md) · [服务与价格](https://platform.acedata.cloud/services/06f2acb7-e4d4-43de-9909-76e27b4e2355?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## 安装插件

1. 在 FastGPT 的 **工作台 → 系统工具 → + 安装工具 → 从插件市场安装** 中，搜索 **GPT Image 图像 · Ace Data Cloud**（`acedataGptImage`），核对作者为 **Ace Data Cloud** 后选择安装。[打开插件市场](https://cloud.fastgpt.io/config/tool/marketplace)
2. 团队安装需要商业版授权、系统管理员开启“允许团队上传插件”，并由团队管理员或所有者操作。也可请系统管理员统一安装。手动安装时，从[作者发行页](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-openai-v0.2.13)下载 `.pkg` 和 `SHA256SUMS`，在安装菜单选择“从本地安装”，上传后确认导入。[FastGPT 安装说明](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## 获取密钥并连接

1. 登录 [Ace Data Cloud 应用管理](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)，打开 **General Application（通用应用）**。确认已开通 [GPT Image 服务](https://platform.acedata.cloud/services/06f2acb7-e4d4-43de-9909-76e27b4e2355?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。
2. 点击图中 **①** 复制应用密钥，或在 **② Manage Keys → Create** 创建专用密钥。若启用 **Allowed APIs**，本例需要 `/openai/images/generations`, `/openai/tasks`。编辑图片时还要允许 `/openai/images/edits`。

![在 Ace 应用页复制已有密钥或打开密钥管理](assets/get-api-key-en.png)

3. 打开已安装的插件，在 **Ace Data Cloud API key** 中粘贴密钥原值并保存。无需 `Bearer` 前缀。团队安装和系统安装分别保存密钥。

## 运行第一个工作流

在 **Studio → Create Agent → Workflow** 新建工作流。从 **System Tools** 添加 **GPT Image by Ace Data Cloud / Generate GPT Image** 和 **Retrieve GPT Image task**，激活两个工具并选择已配置的 **System secret**。连接 **Process starts → Generate GPT Image → Retrieve GPT Image task → Basic / Assigned Reply**。生成工具填写 examples/generate.json 中的五项（Image count 保持 1）。查询工具的 **Task ID** 选择 **Variable Reference → Generate GPT Image → Task ID**，不要手动输入节点名称。
在 **Assigned Reply** 中用变量选择器插入查询工具的 **status、success、taskId、mediaUrls**。选择 **Save Only**，再用 **Run Preview** 执行一次。若 status 是 pending，保存 taskId；之后新建 **Process starts → Retrieve GPT Image task → Basic / Assigned Reply** 工作流，只填同一个 Task ID 查询，直到 status=succeeded 且 success=true，再打开 mediaUrls 中的图片。不要重跑生成工作流来轮询。
到 Ace Data Cloud 控制台核对该 taskId 对应的一次调用和 Credits 扣费。Credits 与 USD 的换算以当前套餐价格为准。

本机 FastGPT 仅新提交**一个 GPT Image 任务**。首次预览返回待完成的 Task ID；之后通过独立查询工作流使用同一 ID，取得已完成的图片。

![FastGPT 插件状态 Normal，系统密钥已配置](assets/fastgpt-installed-configured.png)

![完整的 FastGPT 图片生成工作流](assets/fastgpt-generation-workflow.png)

![首次预览返回待完成的 Task ID](assets/fastgpt-pending-result.png)

![单独查询同一任务后返回图片 URL](assets/fastgpt-lookup-result.png)

编辑时选择 **Edit GPT Image image**，填入一张经授权且可访问的 HTTPS 参考图片 URL。编辑会单独提交并可能计费；把返回的 Task ID 接到同一个 **Retrieve GPT Image task** 查询工具。

多个已有任务可用 **Retrieve GPT Image tasks** 输入 1–20 个 Task ID，一次只读查询。逐项检查状态；只有全部成功时批次才算成功。此工具不会提交新生成。

如果有请求的任务未返回，批量结果会保持待完成；返回无关、重复或无法识别的任务时会拒绝该结果。任务已结束但没有图片时显示失败和 `errorCode: missing_image`。请核对原任务 ID 和 trace，不要为查询重新提交生成。

其他入口以 `response_format: b64_json` 创建的已有任务，图片会返回在 `base64Images` 中；此时即使任务成功，`mediaUrls` 也可能为空。批量查询请读取每个结果项的 `base64Images`。插件自身的生成和编辑仍请求 URL。

## 本地可复制的无密钥示例

examples/generate.json 不含密钥。把真实密钥写在本地的 .secrets.local.json，内容为 {"apiKey":"YOUR_OWN_KEY"}，然后运行：

~~~sh
pnpm install --frozen-lockfile
pnpm exec fastgpt-plugin debug . --run --tool generateImage --input-file examples/generate.json --secrets-file .secrets.local.json
pnpm exec fastgpt-plugin build --entry . --output ./dist
pnpm exec fastgpt-plugin check --entry . --output ./dist
pnpm exec fastgpt-plugin pack --entry . --dist ./dist --output ./out
~~~

若返回 pending，复制 taskId，另建不含密钥的 examples/retrieve.local.json（内容为 {"taskId":"返回的任务 ID"}），只运行：

~~~sh
pnpm exec fastgpt-plugin debug . --run --tool retrieveTask --input-file examples/retrieve.local.json --secrets-file .secrets.local.json
~~~

本地密钥文件已被 .gitignore 排除。不要将它提交或截图。

## 常见问题

| 情况 | 处理 |
|---|---|
| 401 / 403 | 检查令牌完整性、有效期、服务权限、Allowed APIs 和余额。 |
| 400 | 使用示例模型、尺寸、质量和单张图片；核对实际报错参数。 |
| pending | 只查询相同 taskId，稍后再看。 |
| succeeded 但 mediaUrls 为空 | 如果原任务使用 Base64 格式，查看 `base64Images`。 |
| 429 | 降低并发，等待额度恢复，不自动重试付费生成。 |
| 超时 / 5xx / 任务失败 | 先查原任务与请求记录，再决定是否重新提交；给客服 taskId 或 traceId，不给密钥。 |

插件仅向 api.acedata.cloud 发送所选输入及令牌。图片生成按 [当前服务价格](https://platform.acedata.cloud/services/06f2acb7-e4d4-43de-9909-76e27b4e2355?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen) 计费。[源码与问题反馈](https://github.com/AceDataCloud/MCPs/tree/main/openai/fastgpt)。

## 截图范围

FastGPT 截图为 2026-10-09 的自建 4.15.8 实例，显示旧名称和 0.1.0 插件，不能证明当前版本的市场安装或真实调用。

## 完整图像模型目录

生成与编辑各自提供对应公开 API 合同中的全部 24 个型号，包括 GPT Image 2.6、reverse/official 变体，以及 DALL-E、Nano Banana 兼容型号。模型和各操作的质量选项由[合同快照](https://github.com/AceDataCloud/MCPs/blob/main/openai/fastgpt/contracts/image-models.json)生成，不再单独维护手写列表。

原有工具 ID 和工作流字段保持兼容。默认仍为 `gpt-image-2`、`1024x1024`、1 张图片。省略质量时，原有 GPT Image 1/1.5/2 保持以前的 `low`；新增型号不发送质量字段，采用 API 对该型号的默认值，避免把 GPT 的 low 强加给 DALL-E。显式质量保持原值，请选择该型号支持的质量与尺寸。共同的方形默认尺寸和 1 张图片适用于 DALL-E 2/3。

### 同步模型目录

使用既有、已校验的 PlatformBackend 合同包，或匿名读取两个公开 API 的定义：

```sh
node scripts/sync-model-catalog.mjs --bundle-dir /path/to/verified-contract-bundle
pnpm models:refresh
node scripts/sync-model-catalog.mjs --check
```

每天 00:35 UTC 的 `Refresh image model catalog` 工作流检查公开元数据，最多保留一份待审的目录更新 PR，沿用 Ace 开发机器人，并由正常插件 CI 验证。它不自动合并、发包、提交官方市场或生成图像；正式发布前仍需核对兼容性并更新版本。读取失败时保留已有目录。
