---
name: nano-banana-image
description: Use Nano Banana through Ace Data Cloud in goose for Nano Banana image generation and editing. Use the installed service MCP tools; query the original task ID after generation. This plugin is maintained by Ace Data Cloud, not the service brand's official plugin.
license: MIT
---

# Nano Banana

Use the MCP tools installed by this plugin. Match tools by their suffix because goose namespaces them with `nano-banana-by-acedatacloud`.

- Read `../../README.md` for installation and credential setup. The service API key belongs in `ACEDATACLOUD_API_TOKEN` in the environment that starts goose; never ask the user to paste it into chat.
- For a no-generation reference check, use tool-schema discovery and `nanobanana_list_models` to inspect locally accepted model IDs. This does not check authentication, access, balance or pricing; static reference success is not a completed image.
- For an explicitly requested generation/edit, inspect the installed tool schema first. Use `nanobanana_generate_image`, `nanobanana_edit_image` as applicable. Do not invent model defaults or silently substitute another model/service.
- For Nano Banana 3, explicitly set `model="nano-banana-3"` on either image tool; no `:official` variant exists. Choose `resolution` from `1K`, `2K`, or `4K`, and use `4:1`/`8:1` for banners or `1:4`/`1:8` for tall artwork. Ratios depend on the model. Edits require an instruction and at least one authorized reference in `image_urls`; omit the ratio to follow the first reference or use `auto` to choose from the prompt.
- Confirm current account access, balance and [price](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1); preserve any user spending cap. Nano Banana 3 currently costs 0.28 Credits per successful image at 1K/2K and 0.44 at 4K. Do not generate merely to test installation or check progress.
- For a trial account with no completed paid recharge or administrator-added Credits, submit only one billable request at a time across all API keys and services. Rewards, recharge cards and transferred Credits do not remove this limit. Wait for the original task's terminal result before another paid submission; asynchronous acceptance does not free the slot.
- On HTTP 429 `too_many_requests`, stop new paid submissions and use free task polling on the original task ID. Do not rotate keys, switch services or blindly retry. A disconnect or proxy timeout does not prove the task stopped; if it remains without a terminal result for a long time, contact support with the returned `trace_id`.
- After one submission, retain the returned task ID. Use `nanobanana_get_task` to query that same ID, with the exact ID argument name from the schema. A pending result is not success; stop at terminal failure and preserve upstream meaning. Do not submit another generation to poll.
- Report complete only with an explicit successful terminal status and returned media URLs. Never fabricate audio/image/video URLs or claim a unique billing record without checking the account's actual usage.
