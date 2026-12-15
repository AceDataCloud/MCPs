# Wan for FastGPT

Generate a Wan video from a prompt and retrieve the finished clip in the same workflow.

[简体中文](https://github.com/AceDataCloud/MCPs/blob/main/wan/fastgpt/README_zh_CN.md) · [Service and pricing](https://platform.acedata.cloud/services/f35a16da-726b-425f-96ba-bec7436cfc23?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## Install the plugin

1. In FastGPT, open **Workspace → System Tools → Install tools → Install from Marketplace**. Search for **Ace Data Cloud Wan** (`acedataWan`), check that the author is **Ace Data Cloud**, and select **Install**. [Open Marketplace](https://cloud.fastgpt.io/config/tool/marketplace)
2. Team installation requires a commercial license, the **Allow team plugin uploads** setting, and a team admin or owner. A system admin can also install the plugin centrally. For local installation, download the `.pkg` and `SHA256SUMS` from the [author release](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-wan-v0.2.12), choose **Install from local**, upload the package and confirm the import. [FastGPT installation guide](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

## Get an API key and connect

1. Sign in to [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen), open **General Application**, and check access to the [Wan service](https://platform.acedata.cloud/services/f35a16da-726b-425f-96ba-bec7436cfc23?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).
2. Use **①** in the screenshot to copy an application key, or open **② Manage Keys → Create** for a dedicated key. If you restrict **Allowed APIs**, enable `/wan/videos`, `/wan/tasks` for this example.

![Copy an application key or open Manage Keys in the Ace console](assets/get-api-key-en.png)

3. Open the installed plugin’s settings. Paste the raw key into **Ace Data Cloud API key** and save. Omit the `Bearer` prefix. Team and system installations store their credentials separately.

## Run your first workflow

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

## Model and reference inputs

Wan 2.6 i2v/i2v-flash use image2video mode and a first-frame image; r2v uses image2video mode with up to three reference video URLs. For the default Wan 3 model, supply references in the typed **Typed media** list: use `first_frame` for an image, `reference_video` for a video, and `reference_audio` for audio. Wan 3 infers its mode from `media` and does not use the Wan 2.6 reference fields. Frame media cannot be mixed with reference media. The model field remains free text; choose the documented mode, resolution, duration and references for the selected model. Wan 2.6 durations are 5, 10, or 15 seconds.

For Wan 2.7 and Wan 2.6 Reference Flash, use the exact model ID and 720P or 1080P. Use **Typed media** for frames, continuation, references and editing; the old Mode field is ignored for these models. See the [Wan video guide](https://platform.acedata.cloud/documents/wan-videos?lang=en) for model-specific requirements. For `wan2.7-videoedit`, supply a `video` item; omit Duration or set it to `0` to keep the source length, and choose `origin` under **Wan 2.7 edit audio** to retain its sound.

The Model field lists the current published models in its help text and accepts exact model IDs as free text. Its catalog is generated from the public API contract. A daily workflow proposes draft source updates for review.

## Test from the command line

[examples/generate.json](https://github.com/AceDataCloud/MCPs/blob/main/wan/fastgpt/examples/generate.json) uses `wan2.7-t2v` (plugin v0.2.13 or later) and contains no credentials. Create a local .secrets.local.json containing {"apiKey":"YOUR_OWN_KEY"}, then:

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
| 401 / 403 | Check key, expiration, Wan access, Allowed APIs, and balance. |
| 400 | Start with the exact first-run fields and inspect the rejected parameter. |
| pending / no media | Query only the same task ID later. |
| 429 | Wait and lower concurrency; never enable automatic paid generation retries. |
| timeout / 5xx / failed | Inspect the original task and request history before resubmitting. Give support the task or trace ID, never your key. |

The plugin sends the selected inputs and token to api.acedata.cloud. Calls follow [current pricing](https://platform.acedata.cloud/services/f35a16da-726b-425f-96ba-bec7436cfc23?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen). [Privacy](https://github.com/AceDataCloud/MCPs/blob/main/wan/fastgpt/PRIVACY.md) · [Source and support](https://github.com/AceDataCloud/MCPs/issues).
