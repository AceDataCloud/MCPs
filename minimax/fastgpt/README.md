# MiniMax for FastGPT

Generate video from text or reference frames with MiniMax H3.

[简体中文](https://github.com/AceDataCloud/MCPs/blob/main/minimax/fastgpt/README_zh_CN.md) · [Service and pricing](https://platform.acedata.cloud/services/2add8a2a-3577-4a0f-8fd4-e08aaabe8290?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## Install the plugin

1. In FastGPT, open **Workspace → System Tools → Install tools → Install from Marketplace**. Search for **Ace Data Cloud MiniMax H3** (`acedataMiniMax`), check that the author is **Ace Data Cloud**, and select **Install**. [Open Marketplace](https://cloud.fastgpt.io/config/tool/marketplace)
2. Team installation requires a commercial license, the **Allow team plugin uploads** setting, and a team admin or owner. A system admin can also install the plugin centrally. For local installation, download the `.pkg` and `SHA256SUMS` from the [author release](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-minimax-v0.2.9), choose **Install from local**, upload the package and confirm the import. [FastGPT installation guide](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## Get an API key and connect

1. Sign in to [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen), open **General Application**, and check access to the [MiniMax service](https://platform.acedata.cloud/services/2add8a2a-3577-4a0f-8fd4-e08aaabe8290?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).
2. Use **①** in the screenshot to copy an application key, or open **② Manage Keys → Create** for a dedicated key. If you restrict **Allowed APIs**, enable `/minimax/videos`, `/minimax/tasks` for this example.

![Copy an application key or open Manage Keys in the Ace console](assets/get-api-key-en.png)

3. Open the installed plugin’s settings. Paste the raw key into **Ace Data Cloud API key** and save. Omit the `Bearer` prefix. Team and system installations store their credentials separately.

## Run your first workflow

In **Studio → Create Agent → Workflow**, start with **Process starts**. From **System Tools**, add **Ace Data Cloud MiniMax H3 / Generate video** and **Retrieve task**. Activate both tools with the configured **System secret**. Connect **Process starts → Generate video → Retrieve task → Basic / Assigned Reply**. Enter:

| Generate field | First-run value |
|---|---|
| Model | MiniMax-H3 |
| Resolution | 768P |
| Duration | 4 |
| Ratio | 16:9 |

**Prompt**: A teal cube slowly rotates on a cream tabletop, studio lighting, no text.

For frame-guided generation, optionally supply **First frame image**, **Last frame image**, or both; a last frame can be used alone. Select `adaptive` for the image's aspect ratio. For multimodal reference generation, instead supply up to 9 reference images, 3 videos and 3 audios, with at most 12 reference files in total. Frame inputs and reference inputs cannot be mixed. Each media value may be a public HTTPS URL, an existing `mm_file://` reference, or a matching Base64 data URI. The complete request must be at most 64 MB; check the [media format, size and duration limits](https://platform.acedata.cloud/documents/minimax-videos-integration?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen) before use. Text-only generation requires a non-adaptive ratio. Use only material you are authorized to process.

For **Retrieve task → Task ID**, choose **Variable Reference → Generate video → Task ID**. In **Assigned Reply**, insert the Retrieve task outputs (status, success, taskId, mediaUrls, and costCredits) with the variable picker. Choose **Save Only**, then **Run Preview** once. If status is pending, save taskId. To check later, create a separate **Process starts → Retrieve task → Basic / Assigned Reply** workflow and enter that same ID. Running the generation workflow again submits and bills another generation.

When status is succeeded and success is true, open a link from mediaUrls. Match the task ID and reported Credits with Ace Data Cloud request history; pricing and your package exchange rate may change.

The FastGPT screenshots below show installation and a **read-only query of a previously generated task**. They do not show a new FastGPT generation.

![Installed plugin with Normal status and Configured system key](assets/fastgpt-installed-configured.png)

![FastGPT workflow querying a previously generated task](assets/fastgpt-lookup-workflow.png)

![Previously generated media returned in FastGPT Run Preview](assets/fastgpt-lookup-result.png)

For several existing tasks, **Retrieve tasks** accepts 1–20 Task IDs and queries them in one read-only call. Check each item’s status; a batch is complete only when all items succeed. This does not submit new generation.

A batch stays pending if a requested task is missing or a returned task ID cannot be matched. Verify the existing IDs; do not submit generation again.

## Test from the command line

[examples/generate.json](https://github.com/AceDataCloud/MCPs/blob/main/minimax/fastgpt/examples/generate.json) contains no credentials. Create a local .secrets.local.json containing {"apiKey":"YOUR_OWN_KEY"}, then:

~~~sh
pnpm install --frozen-lockfile
pnpm exec fastgpt-plugin debug . --run --tool generate --input-file examples/generate.json --secrets-file .secrets.local.json
pnpm exec fastgpt-plugin build --entry . --output ./dist
pnpm exec fastgpt-plugin check --entry . --output ./dist
pnpm exec fastgpt-plugin pack --entry . --dist ./dist --output ./out
~~~

For a pending result, create a local examples/retrieve.local.json with {"taskId":"THE_RETURNED_TASK_ID"}. Use the same secret file and run only:

~~~sh
pnpm exec fastgpt-plugin debug . --run --tool retrieveTask --input-file examples/retrieve.local.json --secrets-file .secrets.local.json
~~~

Local secret files are ignored by Git. Do not publish them.

## Troubleshooting

| What you see | What to do |
|---|---|
| 401 / 403 | Check key, expiration, MiniMax H3 access, Allowed APIs, and balance. |
| 400 | Start with the exact first-run fields and inspect the rejected parameter. |
| pending / no media | Query only the same task ID later. |
| 429 | Wait and lower concurrency; never enable automatic paid generation retries. |
| timeout / 5xx / failed | Inspect the original task and request history before resubmitting. Give support the task or trace ID, never your key. |

The plugin sends the selected inputs and token to api.acedata.cloud. Calls follow [current pricing](https://platform.acedata.cloud/services/2add8a2a-3577-4a0f-8fd4-e08aaabe8290?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen). [Privacy](https://github.com/AceDataCloud/MCPs/blob/main/minimax/fastgpt/PRIVACY.md) · [Source and support](https://github.com/AceDataCloud/MCPs/issues).
