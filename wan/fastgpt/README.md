# Ace Data Cloud Wan for FastGPT

Ace Data Cloud maintains this community integration.

Generate video and retrieve the result in a FastGPT workflow. [简体中文](README_zh_CN.md) · [Current pricing](https://platform.acedata.cloud/models)

## Model and reference inputs

Wan 2.6 i2v/i2v-flash use image2video mode and a first-frame image; r2v uses image2video mode with up to three reference video URLs. For the default Wan 3 model, supply references in the typed **Wan 3 reference media** list: use `first_frame` for an image, `reference_video` for a video, and `reference_audio` for audio. Wan 3 infers its mode from `media` and does not use the Wan 2.6 reference fields. Frame media cannot be mixed with reference media. The model field remains free text; choose the documented mode, resolution, duration and references for the selected model. Wan 2.6 durations are 5, 10, or 15 seconds.

The Model field lists the current published models in its help text and accepts exact model IDs as free text. Its catalog is generated from the public API contract. A daily workflow proposes draft source updates for review.


## Quick start

### 1. Install

Use FastGPT 4.15 or later. Search the [FastGPT Marketplace](https://cloud.fastgpt.io/config/tool/marketplace) for **Ace Data Cloud Wan** by **Ace Data Cloud**. Use 0.2.8 or later for the completed video and identity checks described below. If the Marketplace still offers an older version, a system administrator can install the [author release package](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-wan-v0.2.9). Team installation requires a team administrator or owner, a FastGPT commercial license, and the team plugin upload setting. [FastGPT installation guide](https://github.com/labring/FastGPT/blob/main/document/content/plugin/team-installation.mdx)

### 2. Get an API key

Sign in to [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications), open **General Application**, and confirm **Wan** access, balance, and current price. Copy the key using icon **1** below; or select **2 Manage Keys → Create** for a separate FastGPT key. If **Allowed APIs** is enabled, include both /wan/videos and /wan/tasks. In the FastGPT plugin configuration, paste only the key into **Ace Data Cloud API key**, without Bearer or quotes.

![Actual Ace Data Cloud application screen with the key redacted](assets/get-api-key-en.png)

### 3. Build the first workflow

In **Studio → Create Agent → Workflow**, start with **Process starts**. From **System Tools**, add **Ace Data Cloud Wan / Generate video** and **Retrieve task**. Activate both tools with the configured **System secret**. Connect **Process starts → Generate video → Retrieve task → Basic / Assigned Reply**. Enter:

| Generate field | First-run value |
|---|---|
| Model | wan3.0-video |
| Duration | 5 |
| Resolution | 720P |
| Ratio | 16:9 |
| Audio | false |

**Prompt**: A teal cube slowly rotates on a cream tabletop, studio lighting, no text.

For **Retrieve task → Task ID**, choose **Variable Reference → Generate video → Task ID**. In **Assigned Reply**, insert the Retrieve task outputs (status, success, taskId, mediaUrls, and costCredits) with the variable picker. Choose **Save Only**, then **Run Preview** once. If status is pending, save taskId. To check later, create a separate **Process starts → Retrieve task → Basic / Assigned Reply** workflow and enter that same ID. Running the generation workflow again submits and bills another generation.

When status is succeeded and success is true, play the video from mediaUrls. The result also includes videoId when reported by the API. A finished task without a video URL returns failed with `missing_video`. Match the task ID and reported Credits with Ace Data Cloud request history.

The FastGPT screenshots below show installation and a **read-only query of a previously generated task**. They do not show a new FastGPT generation.

![Installed plugin with Normal status and Configured system key](assets/fastgpt-installed-configured.png)

![FastGPT workflow querying a previously generated task](assets/fastgpt-lookup-workflow.png)

![Previously generated media returned in FastGPT Run Preview](assets/fastgpt-lookup-result.png)

For several existing tasks, **Retrieve tasks** accepts 1–20 Task IDs and queries them in one read-only call. Check each item’s status; a batch is complete only when all items succeed. This does not submit new generation.

A batch stays pending if the response omits a requested task. A response with foreign or duplicate task records is rejected. Verify the original IDs and query them again.

### 4. Copyable no-key example

[examples/generate.json](examples/generate.json) contains no credentials. Create a local .secrets.local.json containing {"apiKey":"YOUR_OWN_KEY"}, then:

~~~sh
pnpm install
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

| What you see | What to do |
|---|---|
| 401 / 403 | Check key, expiration, Wan access, Allowed APIs, and balance. |
| 400 | Start with the exact first-run fields and inspect the rejected parameter. |
| pending / no media | Query only the same task ID later. |
| 429 | Wait and lower concurrency; never enable automatic paid generation retries. |
| timeout / 5xx / failed | Inspect the original task and request history before resubmitting. Give support the task or trace ID, never your key. |

The plugin sends the selected inputs and token to api.acedata.cloud. Calls follow [current pricing](https://platform.acedata.cloud/models). [Privacy](PRIVACY.md) · [Source and support](https://github.com/AceDataCloud/MCPs/issues).
