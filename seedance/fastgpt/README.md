# Seedance by Ace Data Cloud for FastGPT

This independent plugin is maintained by **Ace Data Cloud** and uses your Ace application API token. It integrates Seedance; it is not an official Seedance or FastGPT plugin.

Generate Seedance video and retrieve the result in a FastGPT workflow. [简体中文](README_zh_CN.md) · [Current pricing](https://platform.acedata.cloud/models)

## Model and reference inputs

Use First frame image URL for image-to-video models; an optional Last frame image URL requires a first frame. Seedance 2.x/2.5 reference images, videos and audio have separate URL lists and are forwarded as their documented content types and roles. The lists accept at most 30 images, 10 videos and 10 audio clips; the selected model may have lower limits. Select references supported by the chosen model.

The Model field lists the current published models in its help text and still accepts exact model IDs as free text. Its catalog is generated from the public API contract. A daily workflow proposes a draft source update; it never publishes a package or runs generation. Review and release are separate. Existing tool IDs, text-generation defaults and task lookup behavior are preserved. No paid model execution was performed for this update.


## Quick start

### 1. Install

[FastGPT plugin Marketplace](https://cloud.fastgpt.io/config/tool/marketplace) · [Community listing review](https://github.com/labring/fastgpt-community-plugins/pull/75). The review link is not an install button.

Use FastGPT 4.15 or later. Search the Marketplace for **Seedance by Ace Data Cloud** and verify the author is **Ace Data Cloud**. Use version 0.2.8 or later so the documented generation defaults are applied. If the Marketplace still supplies an older version, an eligible administrator can install the published package below.

For a current administrator installation, download the [published .pkg and checksum](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-seedance-v0.2.12). A system administrator can upload it through plugin management. A **team administrator or owner** can also upload/confirm a .pkg in **Tools → Add plugin → Upload plugin** if the system administrator has enabled **team plugin uploads**. That switch also controls team Marketplace installation; an ordinary team member cannot install plugins. Team and system installations use separate credentials.

This is the [current official team-installation mechanism](https://github.com/labring/FastGPT/blob/main/document/content/plugin/team-installation.mdx), read on 2026-10-19. Availability on a particular Cloud workspace depends on its plan, current version, enabled features and your role; do not create another account merely because an upload control is missing. Ask that workspace's administrator which existing role/setting applies. A local/team upload is private to that installation/team and does not establish public Marketplace listing.

The community tool listing is separate from a native third-party provider listing, which requires a separate cooperation application under the [maintainer's guidance](https://github.com/labring/FastGPT/pull/8017#issuecomment-6257574098). A GitHub package is not an endorsement by FastGPT.

### 2. Get an API key

New account? Register and sign in first. Open **General Application** in Applications. This token belongs to Ace Data Cloud, not your FastGPT login.

Sign in to [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications), open **General Application**, and confirm **Seedance** access, balance, and current price. Copy the key using icon **1** below; or select **2 Manage Keys → Create** for a separate FastGPT key. If **Allowed APIs** is enabled, include both /seedance/videos and /seedance/tasks. In the FastGPT plugin configuration, paste only the key into **Ace Data Cloud API key**, without Bearer or quotes.

![Actual Ace Data Cloud application screen with the key redacted](assets/get-api-key-en.png)

To create an optional dedicated token, choose **Manage Keys → Create**, give it a name such as `FastGPT Seedance`, set only the expiration and API restrictions you need, then create and copy it. Use the service and task paths listed above.

This is a real Ace Console screenshot reused from the [Suno Dify source guide](https://github.com/AceDataCloud/SunoDify/blob/8d3d03570e73324220f111f7fe343da0792a8071/README.md), 2026-10-08/09. Use your own FastGPT token name. No live credential is shown.

### 3. Build the first workflow

In **Studio → Create Agent → Workflow**, start with **Process starts**. From **System Tools**, add **Seedance by Ace Data Cloud / Generate Seedance video** and **Retrieve Seedance task**. Activate both tools with the configured **System secret**. Connect **Process starts → Generate Seedance video → Retrieve Seedance task → Basic / Assigned Reply**. Enter:

| Generate field | First-run value |
|---|---|
| Model | doubao-seedance-2-0-mini-260615 |
| Resolution | 480p |
| Ratio | 16:9 |
| Duration | 4 |
| Generate Audio | false |

**Prompt**: A teal paper cube slowly rotates on a cream studio background. Static camera, no text.

For **Retrieve Seedance task → Task ID**, choose **Variable Reference → Generate Seedance video → Task ID**. In **Assigned Reply**, insert the Retrieve Seedance task outputs (status, success, taskId, mediaUrls, and costCredits) with the variable picker. Choose **Save Only**, then **Run Preview** once. If status is pending, save taskId. To check later, create a separate **Process starts → Retrieve Seedance task → Basic / Assigned Reply** workflow and enter that same ID. Running the generation workflow again submits and bills another generation.

When status is succeeded and success is true, open a link from mediaUrls. Match the task ID and reported Credits with Ace Data Cloud request history; pricing and your package exchange rate may change.

The FastGPT screenshots below show installation and a **read-only query of a previously generated task**. They do not show a new FastGPT generation.

![Installed plugin with Normal status and Configured system key](assets/fastgpt-installed-configured.png)

![FastGPT workflow querying a previously generated task](assets/fastgpt-lookup-workflow.png)

![Previously generated media returned in FastGPT Run Preview](assets/fastgpt-lookup-result.png)

For several existing tasks, **Retrieve Seedance tasks** accepts 1–20 Task IDs and queries them in one read-only call. Check each item’s status; a batch is complete only when all items succeed. This does not submit new generation.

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
| 401 / 403 | Check key, expiration, Seedance access, Allowed APIs, and balance. |
| 400 | Start with the exact first-run fields and inspect the rejected parameter. |
| pending / no media | Query only the same task ID later. |
| 429 | Wait and lower concurrency; never enable automatic paid generation retries. |
| timeout / 5xx / failed | Inspect the original task and request history before resubmitting. Give support the task or trace ID, never your key. |

The plugin sends the selected inputs and token to api.acedata.cloud. Calls follow [current pricing](https://platform.acedata.cloud/models). [Privacy](PRIVACY.md) · [Source and support](https://github.com/AceDataCloud/MCPs/issues).

## Screenshot scope

FastGPT screenshots below/above are real self-hosted FastGPT 4.15.8 test captures from 2026-10-09. They show the earlier display names and plugin 0.1.0. The historical images show that earlier installation and query.

## Final results in 0.2.9

The task tools return finished video links in `mediaUrls` and the API-reported length in `durationSeconds` when supplied. Pending tasks retain the original ID. A finished result without a video reports `missing_video`.

For Seedance 2.0, include an image or video alongside reference audio. Seedance 2.5 also accepts an audio-only reference.
