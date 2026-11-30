# GPT Image in Glama

[简体中文](#中文操作指南) · [GPT Image profile source](../GPT_IMAGE.md) · [Current models and price](https://platform.acedata.cloud/models?utm_source=glama&utm_medium=referral&utm_campaign=evergreen)

Use the **GPT Image-only profile**, not the generic OpenAI remote server. The published `mcp-openai-pro` package accepts `--profile gpt-image` and exposes exactly five tools: `gpt_image_generate`, `gpt_image_edit`, `gpt_image_get_task`, `gpt_image_list_tasks`, and `gpt_image_list_models`. It reuses the maintained Ace client and task/error handling. This integration is provided by Ace Data Cloud, not endorsed by OpenAI.

## 1. Open the GPT Image Connector

Open [GPT Image on Glama](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-gpt-image). The Connector displays the dedicated `https://gpt-image.mcp.acedata.cloud/mcp` endpoint. The [official MCP Registry entry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.AceDataCloud%2Fmcp-gpt-image/versions/latest) provides that endpoint and the current stdio package version.

This real **2026-10-17 Suno page** illustrates Glama's directory navigation only. It is not a GPT Image listing, authorization screen or successful image result. Glama may change its controls.

![Real Glama Suno listing used only as a directory navigation reference](images/glama-suno-20261017.jpg)

## 2. Obtain an application API Token

1. [Register/sign in to Ace Data Cloud](https://platform.acedata.cloud/?utm_source=glama&utm_medium=referral&utm_campaign=evergreen), then open [Applications](https://platform.acedata.cloud/console/applications?utm_source=glama&utm_medium=referral&utm_campaign=evergreen).
2. Open **General application**, or choose **Initialize General Application** if it is absent. Check GPT Image model access, the chosen API, expiration, usage limit, current balance and price. No fixed trial allowance is promised.
3. Copy an existing API Key using **①**, or choose **② Manage Keys → Create** to create a separate `Glama GPT Image` key. Values in the source image are redacted.

![Real Ace Applications screenshot: copy an API Key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/get-api-key-en.png)

4. When using **Allowed APIs**, allow the image operation you actually need (`/openai/images/generations` or `/openai/images/edits`) and `/openai/tasks` to retrieve the same task. Creation and task-query permission are separate. Copy the token after creation.

![Real optional dedicated-key creation screen](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/create-api-key-en.png)

These unchanged screenshots come from the [SunoDify source pinned at 8d3d0357](https://github.com/AceDataCloud/SunoDify/blob/8d3d03570e73324220f111f7fe343da0792a8071/README.md), visually checked 2026-10-18. The source example name `Dify tutorial` is not a required Glama name. They show Ace key acquisition, not Glama authorization. Use the raw application API Token; do not copy redaction blocks, prefix it with `Bearer ` in the environment variable, or substitute an account-management platform token.

## 3. Install the five-tool profile

To connect by HTTPS, copy the endpoint from the Glama Connector into your MCP client's private settings. Set the request header `Authorization: Bearer <application-key>`.

For a local stdio connection, use the following configuration in a compatible MCP client.

```json
{
  "mcpServers": {
    "gpt-image-by-ace": {
      "command": "uvx",
      "args": ["mcp-openai-pro", "--profile", "gpt-image"],
      "env": {"ACEDATACLOUD_API_TOKEN": "YOUR_ACE_APPLICATION_TOKEN"}
    }
  }
}
```

`uvx` requires uv on the machine running the process. A Glama-hosted package deployment is a separate action: confirm the actual UI supports these arguments and secret environment storage, and check its terms or cost before deployment. This guide does not assume a new cloud deployment, accept its agreement, or claim that a signed-in package form has been verified.

Keep the token in that client's private credential/environment storage. Do not put it in a prompt, URL, public configuration or screenshot. The dedicated profile does not use a generic remote connector's OAuth configuration; using the generic URL would expose the wrong tool set.

## 4. Free check, then one deliberate generation

Read the connected server's tool list. It must contain the five `gpt_image_*` tools above and exclude general chat, audio, embeddings, DALL-E and Nano Banana. Call `gpt_image_list_models` with empty arguments; it reads static metadata without submitting generation. This proves loading, not the downstream credential, model availability or account balance.

Only after choosing an explicit GPT Image model and approving its [current price](https://platform.acedata.cloud/models?utm_source=glama&utm_medium=referral&utm_campaign=evergreen), call `gpt_image_generate` once with your prompt and selected model. Editing uses `gpt_image_edit` with the schema's ordered image URL list. Do not enable automatic paid retries. No paid generation was performed for this guide.

## 5. Query the original task and inspect the final image

Save the returned `task_id`. Call `gpt_image_get_task` with that same `id` until terminal success or failure; `gpt_image_list_tasks` looks up tasks using its advertised filter fields; use `gpt_image_get_task` for the original ID. A pending task, preview URL, accepted request or green client step is not a finished image. On terminal success, inspect the returned final media in the task response. On failure, stop polling and preserve its safe task/trace ID and error before considering a fresh submission. Never repeat generation merely to poll.

## Troubleshooting

| Symptom | Action |
|---|---|
| Dedicated entry missing from search results | Open the GPT Image Connector link above or use the official Registry entry. |
| Unexpected chat/audio tools | Check the dedicated GPT Image endpoint for HTTPS, or preserve `--profile gpt-image` for stdio. |
| Unknown profile flag | Check the installed package version against the public manifest; an old package may predate the profile. |
| 401 / 403 | Check the raw application Token, model/API access, expiration, limits and balance. Do not bypass a moderation/access denial with a new key. |
| No model supplied | Choose a GPT Image model explicitly after reviewing price; there is no hidden fallback. |
| Pending / missing image | Query the original ID. Do not regenerate for progress. |
| 429 / timeout / failure | Reduce requests and inspect the original task; no automatic paid retry. |

[API reference](https://platform.acedata.cloud/documents/openai?utm_source=glama&utm_medium=referral&utm_campaign=evergreen) · [Source/support](https://github.com/AceDataCloud/OpenAIMCP/issues).

## 中文操作指南

1. 打开 [Glama 的 GPT Image Connector](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-gpt-image)，复制专属 HTTPS 地址 `https://gpt-image.mcp.acedata.cloud/mcp`。
2. [注册或登录 Ace](https://platform.acedata.cloud/?utm_source=glama&utm_medium=referral&utm_campaign=evergreen) → [Applications／我的应用](https://platform.acedata.cloud/console/applications?utm_source=glama&utm_medium=referral&utm_campaign=evergreen) → **General application／通用应用**。缺少时先初始化；核对模型/API权限、有效期、用量、余额和当前价格。
3. 用图中①复制已有Key，或② **Manage Keys → Create**建立专用Token。API限制要同时允许所需图片操作和`/openai/tasks`。图片已打码，原图Dify示例名不要求照抄；不要用平台管理Token代替应用API Token。
4. 使用 HTTPS 时，在客户端私密请求头中填 `Authorization: Bearer <application-key>`。使用本地 stdio 时，保留 `--profile gpt-image` 并将原始 Token 填入 `ACEDATACLOUD_API_TOKEN`。
5. 先检查五工具并调用免费`gpt_image_list_models`；确认实际价格和预算后才提交一次生成/编辑，保存任务ID，之后只查同一ID到终态再展示最终图片。未跑收费示例，没有Glama终态、媒体或账单成功截图。

图源：真实Glama Suno入口图2026-10-17；Ace应用Key图来自固定SunoDify提交，2026-10-18核验、未重画。两者只作对应步骤参考，不证明GPT Image已在Glama上线。
