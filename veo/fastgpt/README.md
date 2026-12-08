# Ace Data Cloud Veo for FastGPT

Generate video and retrieve the result in a FastGPT workflow. [简体中文](README_zh_CN.md) · [Current pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen&utm_content=veofastgpt_readme_pricing)

## Model and reference inputs

Choose image2video or ingredients2video when supplying reference images. The API uses veo31-fast-ingredients for ingredients2video regardless of the Model field and accepts 1–3 images. For image2video, veo31-fast-ingredients accepts up to three images; other models accept up to two frame images. Check the effective model's current price before running. The existing text2video default is unchanged. Upscaling an existing task is outside this generation tool.

The Model field lists the current published models in its help text and still accepts exact model IDs as free text. Its catalog is generated from the public API contract. A daily workflow proposes a draft source update; it never publishes a package or runs generation. Review and release are separate. Existing tool IDs, text-generation defaults and task lookup behavior are preserved. No paid model execution was performed for this update.


## Quick start

### 1. Install

Use FastGPT 4.15 or later. Search FastGPT Marketplace for **Ace Data Cloud Veo** and verify the author is **Ace Data Cloud**. Use version 0.2.5 or later so the documented defaults are applied. If the Marketplace still supplies an older version, a business or self-hosted administrator can build and upload this repository's .pkg. FastGPT Cloud does not currently allow direct custom plugin uploads.

### 2. Get an API key

Sign in to [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen&utm_content=veofastgpt_readme_api_key), open **General Application**, and confirm **Veo** access, balance, and current price. Copy the key using icon **1** below; or select **2 Manage Keys → Create** for a separate FastGPT key. If **Allowed APIs** is enabled, include both /veo/videos and /veo/tasks. In the FastGPT plugin configuration, paste only the key into **Ace Data Cloud API key**, without Bearer or quotes.

![Actual Ace Data Cloud application screen with the key redacted](assets/get-api-key-en.png)

### 3. Build the first workflow

In **Studio → Create Agent → Workflow**, start with **Process starts**. From **System Tools**, add **Ace Data Cloud Veo / Generate video** and **Retrieve task**. Activate both tools with the configured **System secret**. Connect **Process starts → Generate video → Retrieve task → Basic / Assigned Reply**. Enter:

| Generate field | First-run value |
|---|---|
| Model | veo31-fast |
| Aspect Ratio | 16:9 |

**Prompt**: A teal cube on a cream table, gentle camera orbit, studio lighting, no text.

For **Retrieve task → Task ID**, choose **Variable Reference → Generate video → Task ID**. In **Assigned Reply**, insert the Retrieve task outputs (status, success, taskId, mediaUrls, and costCredits) with the variable picker. Choose **Save Only**, then **Run Preview** once. If status is pending, save taskId. To check later, create a separate **Process starts → Retrieve task → Basic / Assigned Reply** workflow and enter that same ID. Running the generation workflow again submits and bills another generation.

When status is succeeded and success is true, open a link from mediaUrls. Match the task ID and reported Credits with Ace Data Cloud request history; pricing and your package exchange rate may change.

The FastGPT screenshots below show installation and a **read-only query of a previously generated task**. They do not show a new FastGPT generation.

![Installed plugin with Normal status and Configured system key](assets/fastgpt-installed-configured.png)

![FastGPT workflow querying a previously generated task](assets/fastgpt-lookup-workflow.png)

![Previously generated media returned in FastGPT Run Preview](assets/fastgpt-lookup-result.png)

For several existing tasks, **Retrieve tasks** accepts 1–20 Task IDs and queries them in one read-only call. Check each item’s status; a batch is complete only when all items succeed. This does not submit new generation.

A batch stays pending if a requested task is missing or a returned task ID cannot be matched. Verify the existing IDs; do not submit generation again.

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
| 401 / 403 | Check key, expiration, Veo access, Allowed APIs, and balance. |
| 400 | Start with the exact first-run fields and inspect the rejected parameter. |
| pending / no media | Query only the same task ID later. |
| 429 | Wait and lower concurrency; never enable automatic paid generation retries. |
| timeout / 5xx / failed | Inspect the original task and request history before resubmitting. Give support the task or trace ID, never your key. |

The plugin sends the selected inputs and token to api.acedata.cloud. Calls follow [current pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen&utm_content=veofastgpt_readme_pricing). [Privacy](PRIVACY.md) · [Source and support](https://github.com/AceDataCloud/MCPs/issues).
