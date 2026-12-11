# Nano Banana for FastGPT

Generate an image or edit a reference image and retrieve the finished output.

[简体中文](https://github.com/AceDataCloud/MCPs/blob/main/nanobanana/fastgpt/README_zh_CN.md) · [Service and pricing](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## Install the plugin

1. In FastGPT, open **Workspace → System Tools → Install tools → Install from Marketplace**. Search for **Nano Banana by Ace Data Cloud** (`acedataNanoBanana`), check that the author is **Ace Data Cloud**, and select **Install**. [Open Marketplace](https://cloud.fastgpt.io/config/tool/marketplace)
2. Team installation requires a commercial license, the **Allow team plugin uploads** setting, and a team admin or owner. A system admin can also install the plugin centrally. For local installation, download the `.pkg` and `SHA256SUMS` from the [author release](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-nanobanana-v0.2.11), choose **Install from local**, upload the package and confirm the import. [FastGPT installation guide](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## Get an API key and connect

1. Sign in to [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen), open **General Application**, and check access to the [Nano Banana service](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).
2. Use **①** in the screenshot to copy the General Application's existing key, or open **② Manage Keys** to copy an existing key. If you restrict **Allowed APIs**, enable `/nano-banana/images`, `/nano-banana/tasks` for this example.

![Copy an application key or open Manage Keys in the Ace console](assets/get-api-key-en.png)

3. Open the installed plugin’s settings. Paste the raw key into **Ace Data Cloud API key** and save. Omit the `Bearer` prefix. Team and system installations store their credentials separately.

## Run your first workflow

In **Studio → Create Agent → Workflow**, start with **Process starts**. From **System Tools**, add **Nano Banana by Ace Data Cloud / Generate Nano Banana image** and **Retrieve Nano Banana task**. Activate both tools with the configured **System secret**. Connect **Process starts → Generate Nano Banana image → Retrieve Nano Banana task → Basic / Assigned Reply**. Enter:

| Generate field | First-run value |
|---|---|
| Model | nano-banana-2-lite |
| Resolution | 1K |
| Aspect Ratio | 1:1 |
| Count | 1 |

**Prompt**: A single teal ceramic cube on a plain cream background, studio product photograph, no text.

For **Retrieve Nano Banana task → Task ID**, choose **Variable Reference → Generate Nano Banana image → Task ID**. In **Assigned Reply**, insert the Retrieve Nano Banana task outputs (status, success, taskId, mediaUrls, and costCredits) with the variable picker. Choose **Save Only**, then **Run Preview** once. If status is pending, save taskId. To check later, create a separate **Process starts → Retrieve Nano Banana task → Basic / Assigned Reply** workflow and enter that same ID. Running the generation workflow again submits and bills another generation.

When status is succeeded and success is true, open a link from mediaUrls. Match the task ID and reported Credits with Ace Data Cloud request history; pricing and your package exchange rate may change.

The FastGPT screenshots below show installation and a **read-only query of a previously generated task**. They do not show a new FastGPT generation.

![Installed plugin with Normal status and Configured system key](assets/fastgpt-installed-configured.png)

![FastGPT workflow querying a previously generated task](assets/fastgpt-lookup-workflow.png)

![Previously generated media returned in FastGPT Run Preview](assets/fastgpt-lookup-result.png)

For edits, **Edit Nano Banana image** accepts one authorized HTTPS reference image URL. It returns a task ID; connect that ID to the same **Retrieve Nano Banana task** tool. Editing is a separate billable submission.

For several existing tasks, **Retrieve Nano Banana tasks** accepts 1–20 Task IDs and queries them in one read-only call. Check each item’s status; a batch is complete only when all items succeed. This does not submit new generation.

A batch stays pending when the API omits an original task. Conflicting or duplicate task IDs produce a lookup error. A finished task with no image reports `missing_image`, while a valid result in the same batch remains available in `items`.

In 0.2.7 and later, for **Edit Nano Banana image**, leave **Aspect Ratio** blank to use the reference image's ratio. Choose `auto` to let the service derive a preset from the instruction, or select an explicit ratio. Nano Banana and Nano Banana 2 Lite accept only `1K`, including their `:official` variants.

## Choose Nano Banana 3

Set **Model** to `nano-banana-3` on Generate or Edit; there is no `nano-banana-3:official` variant. Keep the first workflow's prompt and count, then choose **Resolution** `1K`, `2K`, `4K`, or `8K`. Square `1:1` outputs are 1024, 2048, 4096, or 8192 pixels per side; 8K is exclusive to Nano Banana 3. Nano Banana 3 also supports long ratios `1:4`, `4:1`, `1:8`, and `8:1`; available ratios depend on the model. Edits still require an authorized **Reference image URL** and an edit instruction.

At current pricing, Nano Banana 3 costs 0.28 Credits per successful image at 1K/2K, 0.44 at 4K, and 0.71 at 8K; partial results bill only successful images. On either image tool, **Background** `transparent` requests a PNG with Alpha. To split a reference image, use Edit with **Layers** `true`, **Count** `1`, and **Background** omitted, `auto`, or `opaque`, never `transparent`. One successful layer set is billed once at the selected resolution. After terminal success, `mediaUrls` retains the API's base-to-foreground order: an opaque base followed by aligned transparent PNGs. Open all files and check dimensions, alignment and Alpha channels. Check [current pricing](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen) before submitting. Retrieve the same task to completion and inspect the final image, rather than rerunning Generate or Edit to check progress. Existing defaults remain `nano-banana-2-lite` and `1K`.

## Optional separate integration key

After the first workflow, use **Manage Keys → Create** only if you need an independently revocable key. Review expiration, usage limits and Allowed APIs, then copy the key from the list. See the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).

## Test from the command line

[examples/generate.json](https://github.com/AceDataCloud/MCPs/blob/main/nanobanana/fastgpt/examples/generate.json) selects Nano Banana 3 at 8K and contains no credentials. This is a separate billable example, not a connection check. Create a local .secrets.local.json containing {"apiKey":"YOUR_OWN_KEY"}, then:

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
| 401 / 403 | Check key, expiration, Nano Banana access, Allowed APIs, and balance. |
| 400 | Start with the exact first-run fields and inspect the rejected parameter. |
| pending / no media | Query only the same task ID later. |
| 429 | Wait and lower concurrency; never enable automatic paid generation retries. |
| timeout / 5xx / failed | Inspect the original task and request history before resubmitting. Give support the task or trace ID, never your key. |

The plugin sends the selected inputs and token to api.acedata.cloud. Calls follow [current pricing](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen). [Privacy](https://github.com/AceDataCloud/MCPs/blob/main/nanobanana/fastgpt/PRIVACY.md) · [Source and support](https://github.com/AceDataCloud/MCPs/issues).

## Screenshot scope

FastGPT screenshots below/above are real self-hosted FastGPT 4.15.8 test captures from 2026-10-09. They show the earlier display names and plugin 0.1.0. The screenshots show that earlier installation and query.
