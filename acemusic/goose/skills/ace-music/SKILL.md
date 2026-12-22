---
name: ace-music
description: Create ACE Music songs, lyrics, covers or mashups and retrieve tasks using the ACE Music MCP in goose.
license: MIT
---

Use the plugin's `acemusic_list_models` or `acemusic_get_capabilities` for a free first check. Get the private application key from the environment that starts goose. For a new song submit once using `acemusic_generate_music` or `acemusic_generate_custom_music`. For a cover or mashup use caller-owned audio IDs. These differ from task IDs. Save the task ID and use `acemusic_get_task` until terminal. If the group partially fails, report that status and any tracks actually returned by the service.

Before submitting, check the available balance, key limits and API rate limits; pending requests may reserve Credits. After a disconnect or proxy timeout, query the original task or look it up in task history. On `submission_unknown`, stop polling, read `response.error`, and give support the original task ID and `trace_id`. Do not resubmit.

For MIDI, image and video references, use `acemusic_upload_asset` to import a public HTTPS URL. Save the original task ID. A successful import returns the asset ID and type inside `response.data`. Use both in `acemusic_generate_music` with v1.1. `acemusic_get_asset` reads one asset and `acemusic_list_assets` lists owned assets for free.
