# Nano Banana for FastGPT

根据文字生成图片，或编辑参考图并取回成品。

[English](https://github.com/AceDataCloud/MCPs/blob/main/nanobanana/fastgpt/README.md) · [服务与价格](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## 安装插件

1. 在 FastGPT 的 **工作台 → 系统工具 → + 安装工具 → 从插件市场安装** 中，搜索 **Nano Banana 图像 · Ace Data Cloud**（`acedataNanoBanana`），核对作者为 **Ace Data Cloud** 后选择安装。[打开插件市场](https://cloud.fastgpt.io/config/tool/marketplace)
2. 团队安装需要商业版授权、系统管理员开启“允许团队上传插件”，并由团队管理员或所有者操作。也可请系统管理员统一安装。手动安装时，从[作者发行页](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-nanobanana-v0.2.11)下载 `.pkg` 和 `SHA256SUMS`，在安装菜单选择“从本地安装”，上传后确认导入。[FastGPT 安装说明](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## 获取密钥并连接

1. 登录 [Ace Data Cloud 应用管理](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)，打开 **General Application（通用应用）**。确认已开通 [Nano Banana 服务](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。
2. 点击图中 **①** 复制通用应用的已有密钥，或在 **② Manage Keys** 复制已有密钥。若启用 **Allowed APIs**，本例需要 `/nano-banana/images`, `/nano-banana/tasks`。

![在 Ace 应用页复制已有密钥或打开密钥管理](assets/get-api-key-en.png)

3. 打开已安装的插件，在 **Ace Data Cloud API key** 中粘贴密钥原值并保存。无需 `Bearer` 前缀。团队安装和系统安装分别保存密钥。

## 运行第一个工作流

在 **Studio → Create Agent → Workflow** 新建工作流。从 **System Tools** 添加 **Nano Banana by Ace Data Cloud / Generate Nano Banana image** 和 **Retrieve Nano Banana task**，激活两个工具并选择已配置的 **System secret**。连接 **Process starts → Generate Nano Banana image → Retrieve Nano Banana task → Basic / Assigned Reply**。生成工具按下表填写，其余留空：

| 字段 | 首次运行值 |
|---|---|
| Model | nano-banana-2-lite |
| Resolution | 1K |
| Aspect Ratio | 1:1 |
| Count | 1 |

**Prompt**：A single teal ceramic cube on a plain cream background, studio product photograph, no text.

查询工具的 **Task ID** 选择 **Variable Reference → Generate Nano Banana image → Task ID**。在 **Assigned Reply** 中用变量选择器插入查询工具的 status、success、taskId、mediaUrls 和 costCredits。选择 **Save Only**，再用 **Run Preview** 执行一次。若结果为 pending，保存 taskId；之后新建 **Process starts → Retrieve Nano Banana task → Basic / Assigned Reply** 工作流，只填同一个 Task ID 查询。重跑生成工作流会再次提交并计费。
status=succeeded 且 success=true 后打开 mediaUrls。用 taskId 在 Ace Data Cloud 请求记录核对调用与 Credits；实际套餐换算与价格以当期为准。

以下 FastGPT 截图展示插件安装，以及**通过 FastGPT 只读查询此前已生成的任务**；并非新发起的 FastGPT 生成。

![FastGPT 插件状态 Normal，系统密钥已配置](assets/fastgpt-installed-configured.png)

![FastGPT 查询此前生成任务的工作流](assets/fastgpt-lookup-workflow.png)

![FastGPT Run Preview 返回此前生成的媒体](assets/fastgpt-lookup-result.png)

编辑时选择 **Edit Nano Banana image**，填入一张经授权且可访问的 HTTPS 参考图片 URL。编辑会单独提交并可能计费；把返回的 Task ID 接到同一个 **Retrieve Nano Banana task** 查询工具。

多个已有任务可用 **Retrieve Nano Banana tasks** 输入 1–20 个 Task ID，一次只读查询。逐项检查状态；只有全部成功时批次才算成功。此工具不会提交新生成。

如果有请求的任务未返回，或返回的任务 ID 无法对应，批量结果会保持待完成。请核对已有任务 ID，不要重新提交生成。

0.2.7 起，编辑时可留空 **Aspect Ratio**，使用参考图的比例策略。显式填 `auto` 时按提示词选择比例，也可填写具体比例。Nano Banana 和 Nano Banana 2 Lite（含 `:official`）只支持 `1K`。

批查漏回某个原任务时仍为 pending。任务 ID 冲突或重复会报错。已完成却没有图像的任务显示 `missing_image`，同批其他图像仍可在 `items` 查看。

## 使用 Nano Banana 3

在生成或编辑工具中将 **Model** 设为 `nano-banana-3`，不要添加 `:official`。保留首次工作流的提示词与数量，按需选择 **Resolution** `1K`、`2K`、`4K` 或 `8K`；`1:1` 方图分别为 1024、2048、4096、8192 像素边长。8K 仅限 Nano Banana 3。Nano Banana 3 还支持 `1:4`、`4:1`、`1:8`、`8:1` 等长画幅；可用比例取决于模型。编辑仍需填写经授权的参考图 URL 与修改指令。

当前 Nano Banana 3 的 1K/2K 为每张成功图片 0.28 Credits，4K 为 0.44 Credits，8K 为 0.71 Credits；部分成功时仅按成功张数计费。生成或编辑工具的 **Background** 设为 `transparent` 可返回带 Alpha 通道的 PNG。拆分参考图时使用编辑工具，设置 **Layers** `true`、**Count** `1`，**Background** 留空或选 `auto`、`opaque`，不可搭配 `transparent`。一组成功图层按所选分辨率结算一次。任务成功完成后，`mediaUrls` 保留接口的底图到前景顺序：不透明底图之后是同画布的透明前景 PNG。打开各文件检查尺寸、图层对齐和 Alpha 通道。提交前核对[当前价格](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。只查询同一任务到完成并查看成品，不要重跑生成或编辑来检查进度。默认值仍为 `nano-banana-2-lite` 和 `1K`。

## 可选：独立集成密钥

首次工作流完成后，如需独立撤销的密钥，再使用 **Manage Keys → Create**。核对过期时间、用量限制和 Allowed APIs，然后从列表复制密钥。参阅[详细密钥指南](https://platform.acedata.cloud/documents/platform-credential-create?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)。

## 本地调试

[examples/generate.json](https://github.com/AceDataCloud/MCPs/blob/main/nanobanana/fastgpt/examples/generate.json) 使用 Nano Banana 3 的 8K 分辨率，不含密钥。这是单独计费的生成示例，不是连接检查。把真实密钥写入本地 .secrets.local.json，内容为 {"apiKey":"YOUR_OWN_KEY"}，然后运行：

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

插件只向 api.acedata.cloud 发送所选输入和令牌。[隐私说明](https://github.com/AceDataCloud/MCPs/blob/main/nanobanana/fastgpt/PRIVACY.md) · [源码与问题反馈](https://github.com/AceDataCloud/MCPs/issues)。

## 截图范围

FastGPT 截图为 2026-10-09 的自建 4.15.8 实例，显示旧名称和0.1.0插件。图片记录的是当时的安装和查询。
