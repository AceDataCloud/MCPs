# ACE Music for FastGPT

Create a song from an idea or lyrics, then use its task ID to retrieve the finished tracks.

[简体中文](https://github.com/AceDataCloud/MCPs/blob/main/acemusic/fastgpt/README_zh_CN.md) · [Service and pricing](https://platform.acedata.cloud/services/024e09b4-52cf-5e98-a91a-efedf43104c4?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)

## Install the plugin

1. In FastGPT, open **Workspace → System Tools → Install tools → Install from Marketplace**. Search for **ACE Music by Ace Data Cloud** (`acedataAceMusic`), check that the author is **Ace Data Cloud**, and select **Install**. [Open Marketplace](https://cloud.fastgpt.io/config/tool/marketplace)
2. Team installation requires a commercial license, the **Allow team plugin uploads** setting, and a team admin or owner. A system admin can also install the plugin centrally. For local installation, download the `.pkg` and `SHA256SUMS` from the [author release](https://github.com/AceDataCloud/MCPs/releases/tag/fastgpt-acemusic-v0.2.5), choose **Install from local**, upload the package and confirm the import. [FastGPT installation guide](https://github.com/labring/FastGPT/blob/777de52c2c8d6cacf7373547ceeb65e599282172/document/content/plugin/team-installation.mdx)

![Team plugin installation in the FastGPT Marketplace, from the FastGPT documentation](https://raw.githubusercontent.com/labring/FastGPT/777de52c2c8d6cacf7373547ceeb65e599282172/document/public/imgs/optimized/current/team-plugin-marketplace.png.webp)

## Get an API key and connect

1. Sign in to [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen), open **General Application**, and check access to the [ACE Music service](https://platform.acedata.cloud/services/024e09b4-52cf-5e98-a91a-efedf43104c4?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen).
2. Use **①** in the screenshot to copy an application key, or open **② Manage Keys → Create** for a dedicated key. If you restrict **Allowed APIs**, enable `/acemusic/audios`, `/acemusic/tasks` for this example. For lyrics or reference assets, also allow `/acemusic/lyrics` or `/acemusic/assets` as needed.

![Copy an application key or open Manage Keys in the Ace console](assets/get-api-key-en.png)

3. Open the installed plugin’s settings. Paste the raw key into **Ace Data Cloud application API key** and save. Omit the `Bearer` prefix. Team and system installations store their credentials separately.

## Run your first workflow

To turn a short idea into a playable track, add these nodes to a FastGPT workflow. Select the configured plugin credential when enabling its tools.

![Connect Create song from idea to Retrieve task using task_id, then pass its outputs to Assigned Reply](assets/workflow.png)

| Node | What to enter or connect |
| --- | --- |
| **Process starts** | Add a text input named `idea`. Try “A warm instrumental piano theme for a quiet morning, with a slow tempo.” |
| **ACE Music → Create song from idea** | Map **Music or lyrics idea** (`prompt`) to `idea`. Select `acemusic-v1.1` for **Model**. Leave the optional reference fields empty for this first song. |
| **ACE Music → Retrieve task** | For **Task ID** (`task_id`), use the variable picker to select the original task ID output from **Create song from idea**. |
| **Assigned Reply** | Insert the lookup node’s `task_status`, `task_id` and `audio_urls` outputs. Save and choose **Run Preview**. Generating a song is billable. |

### Get the finished music

The first lookup may run while the song is still rendering. Save `task_id`. To check again, run a workflow containing only **Process starts → Retrieve task → Assigned Reply** with that same ID. Running the creation node again starts a second billable job.

| Lookup result | What to do |
| --- | --- |
| `pending` | Keep the ID and look it up again later. If a connection dropped before an ID appeared, use **List task history** to find the original request. |
| `submission_unknown` | Stop polling and do not resubmit. Check the error in `result` and contact support with the task and trace IDs. |
| `succeeded` | For a song, open a link in `audio_urls` or pass it to the next node. Lyrics and reference imports have different outputs. |
| `partial_failed` | Use any delivered URLs and inspect `result` for the rest of the task. |
| `failed` or `not_found` | Check the original task ID, the owning application, and the request history before submitting again. |

### Other workflows

- **Create song from lyrics** takes your lyrics, style and title. **Import reference MP3** takes a public HTTPS MP3 URL. Save the delivered track ID for **Cover a track** or use two or three compatible owned track IDs for **Blend tracks**.
- **Generate lyrics** takes a prompt and optional style. Read the returned lyrics, or retrieve the original task if it is pending.
- **Import reference asset** supports an enabled MIDI, image or video URL. Retrieve the original task to get `asset_id`. Use the asset ID and its type together when generating with `acemusic-v1.1`. **Get reference asset** and **List reference assets** read your saved assets.
- **Retrieve multiple tasks** takes the original IDs. Check each item in `task_results` and follow up on `missing_task_ids`. **List task history** supports pagination, `audios` or `lyrics` and inclusive Unix timestamps in seconds. When `result.has_more` is true, pass `result.next_cursor` as `cursor`, keep filters and page size, and omit `page`.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| 401 or 403 | Confirm that the stored key belongs to the intended Ace application, has not expired, and permits the selected endpoint. Confirm service access and balance on the application page. |
| A lookup shows no audio | Check `task_status`. A completed lyrics job can return text alone. A reference import returns `asset_id`. |
| A reference upload fails | Verify that the source file is reachable over HTTPS and that its type is enabled. Reference import, song creation and lyrics are priced separately. |

For local package development, run `pnpm install --frozen-lockfile`, `pnpm test`, `pnpm build`, `pnpm check` and `pnpm pack:plugin` from `acemusic/fastgpt/`. Keep the application key in the plugin’s credential settings. [API reference](https://docs.acedata.cloud/openapi/acemusic.json) · [Privacy](https://platform.acedata.cloud/privacy?utm_source=fastgpt&utm_medium=referral&utm_campaign=evergreen)
