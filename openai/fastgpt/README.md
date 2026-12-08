# GPT Image for FastGPT

Generate or edit an image and pass the delivered image URL to another node.

[简体中文](https://github.com/AceDataCloud/MCPs/blob/main/openai/fastgpt/README_zh_CN.md) · [Service and pricing](https://platform.acedata.cloud/services/06f2acb7-e4d4-43de-9909-76e27b4e2355?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## Install the plugin

1. In FastGPT, open **Workspace → System Tools → Install tools → Install from Marketplace**. Search for **GPT Image by Ace Data Cloud** (`acedataGptImage`), check that the author is **Ace Data Cloud**, and select **Install**. [Open Marketplace](https://cloud.fastgpt.io/config/tool/marketplace)
2. Team installation requires a commercial license, the **Allow team plugin uploads** setting, and a team admin or owner. A system admin can also install the plugin centrally. For local installation, download the `.pkg` and `SHA256SUMS` from the [author release](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-openai-v0.2.13), choose **Install from local**, upload the package and confirm the import. [FastGPT installation guide](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## Get an API key and connect

1. Sign in to [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen), open **General Application**, and check access to the [GPT Image service](https://platform.acedata.cloud/services/06f2acb7-e4d4-43de-9909-76e27b4e2355?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).
2. Use **①** in the screenshot to copy an application key, or open **② Manage Keys → Create** for a dedicated key. If you restrict **Allowed APIs**, enable `/openai/images/generations`, `/openai/tasks` for this example. For image editing, also allow `/openai/images/edits`.

![Copy an application key or open Manage Keys in the Ace console](assets/get-api-key-en.png)

3. Open the installed plugin’s settings. Paste the raw key into **Ace Data Cloud API key** and save. Omit the `Bearer` prefix. Team and system installations store their credentials separately.

## Run your first workflow

In **Studio → Create Agent → Workflow**, start with **Process starts**. From **System Tools**, add **GPT Image by Ace Data Cloud / Generate GPT Image** and **Retrieve GPT Image task**. Activate both tools with the configured **System secret**. Connect **Process starts → Generate GPT Image → Retrieve GPT Image task → Basic / Assigned Reply**.

For **Generate GPT Image**, use these first-run values from [examples/generate.json](https://github.com/AceDataCloud/MCPs/blob/main/openai/fastgpt/examples/generate.json):

| Field | Value |
|---|---|
| Prompt | A single blue paper sphere on a plain cream background, clean studio photograph, no text. FastGPT integration test. |
| Model | gpt-image-2 |
| Size | 1024x1024 |
| Quality | low |
| Image count | 1 |

For **Retrieve GPT Image task → Task ID**, choose **Variable Reference → Generate GPT Image → Task ID**; do not type the node name. In **Assigned Reply**, insert **status**, **success**, **taskId**, and **mediaUrls** from Retrieve GPT Image task with the variable picker. Choose **Save Only**, then **Run Preview** once.

If status is **pending**, save its taskId. To check later, create a separate **Process starts → Retrieve GPT Image task → Basic / Assigned Reply** workflow and enter that same ID. Run this lookup in **Run Preview**. Do not rerun the generation workflow to poll: that would buy another image.

When status is **succeeded** and success is **true**, open a URL in mediaUrls. In Ace Data Cloud request history, match the task ID to one generation and its Credits charge. The USD value of Credits depends on your current package rate.

This local FastGPT run submitted **one new GPT Image task**. The first preview returned its task ID while the image was pending; a separate lookup of that same ID returned the completed image.

![Installed plugin with Normal status and Configured system key](assets/fastgpt-installed-configured.png)

![Complete FastGPT generation workflow](assets/fastgpt-generation-workflow.png)

![First preview returned a pending task ID](assets/fastgpt-pending-result.png)

![Separate lookup returned the completed image URL](assets/fastgpt-lookup-result.png)

For edits, **Edit GPT Image image** accepts one authorized HTTPS reference image URL. It returns a task ID; connect that ID to the same **Retrieve GPT Image task** tool. Editing is a separate billable submission.

For several existing tasks, **Retrieve GPT Image tasks** accepts 1–20 Task IDs and queries them in one read-only call. Check each item’s status; a batch is complete only when all items succeed. This does not submit new generation.

A batch stays pending if a requested task is missing. An unrelated, duplicate or unidentified returned task is rejected rather than shown as the requested result. A finished task without an image is marked failed with `errorCode: missing_image`. Verify the original task ID and trace before taking further action; do not submit generation again just to poll.

Existing tasks created with `response_format: b64_json` return their images in `base64Images`; `mediaUrls` may be empty even when the task succeeded. For batch queries, read `base64Images` on each item. This plugin's own generation and edit tools continue to request URLs.

## Published image model catalog

Both generation and editing expose all 24 model IDs in their current public image API contracts, including GPT Image 2.6, reverse/official variants, DALL-E and Nano Banana compatibility IDs. The choices and operation-specific quality options are generated from [the contract snapshot](https://github.com/AceDataCloud/MCPs/blob/main/openai/fastgpt/contracts/image-models.json), not maintained as separate handwritten lists.

Existing tool IDs and workflow fields are unchanged. The default model remains `gpt-image-2`, size `1024x1024` and count `1`. When quality is omitted, the original GPT Image 1/1.5/2 models retain their previous `low` setting. Newly added models omit quality and use the API's model-specific default, so DALL-E is not forced to use an unsupported GPT quality. Explicit quality is preserved; select a quality and size supported by that model. The common default square size and one image are valid for DALL-E 2 and DALL-E 3.

### Refreshing the source catalog

Use the existing verified PlatformBackend contract bundle, or read the two public API contracts without a credential:

```sh
node scripts/sync-model-catalog.mjs --bundle-dir /path/to/verified-contract-bundle
pnpm models:refresh
node scripts/sync-model-catalog.mjs --check
```

The daily `Refresh image model catalog` workflow checks public metadata at 00:35 UTC. It keeps at most one pending catalog-update PR, uses the existing Ace development bot, and lets normal plugin CI validate the proposed update. It does not merge, release a package, update the official marketplace, or call image generation. Review compatibility and bump the release version before publishing a catalog update. A failed metadata request preserves the existing catalog.

## Test from the command line

The [sample input](https://github.com/AceDataCloud/MCPs/blob/main/openai/fastgpt/examples/generate.json) contains no credentials. Create a local .secrets.local.json containing {"apiKey":"YOUR_OWN_KEY"} and run:

~~~sh
pnpm install --frozen-lockfile
pnpm exec fastgpt-plugin debug . --run --tool generateImage --input-file examples/generate.json --secrets-file .secrets.local.json
pnpm exec fastgpt-plugin build --entry . --output ./dist
pnpm exec fastgpt-plugin check --entry . --output ./dist
pnpm exec fastgpt-plugin pack --entry . --dist ./dist --output ./out
~~~

If the result is pending, create a local examples/retrieve.local.json containing {"taskId":"THE_RETURNED_TASK_ID"} and query that same task:

~~~sh
pnpm exec fastgpt-plugin debug . --run --tool retrieveTask --input-file examples/retrieve.local.json --secrets-file .secrets.local.json
~~~

Both local files are ignored by Git. Never publish them or a screenshot of your key.

## Expected result

A completed task returns status=succeeded, success=true, and images in `mediaUrls` or `base64Images`. The taskId lets you check the same request without another generation. Generated media links may expire; save a permitted copy when needed.

## Troubleshooting

| What you see | What to do |
|---|---|
| 401 / 403 | Check the complete key, expiration, OpenAI generation access, Allowed APIs, and balance. |
| 400 | Use the exact example model, size, quality, and one image. Check the invalid parameter. |
| pending | Query the same taskId later. Never regenerate just to poll. |
| succeeded with empty mediaUrls | Check `base64Images` for an existing Base64-format task. |
| 429 | Wait and reduce concurrency. Do not enable automatic paid retries. |
| Timeout, 5xx, or failed task | Inspect the original task and request history before resubmitting. Give support the taskId or traceId, never your key. |

The plugin sends your selected inputs and credential to api.acedata.cloud. Calls follow [current service pricing](https://platform.acedata.cloud/services/06f2acb7-e4d4-43de-9909-76e27b4e2355?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen). [Source and support](https://github.com/AceDataCloud/MCPs/issues).

## Screenshot scope

FastGPT screenshots below/above are real self-hosted FastGPT 4.15.8 test captures from 2026-10-09. They show the earlier display names and plugin 0.1.0; they do not establish current Marketplace installation or live calls.
