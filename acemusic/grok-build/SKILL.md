---
name: ace-music
description: Create songs from a musical idea or supplied lyrics, and retrieve completed ACE Music tracks in Grok Build.
---

# ACE Music

Use the plugin’s `acemusic` MCP at `https://acemusic.mcp.acedata.cloud/mcp`. It uses the Ace application key saved in **Customize → Plugins → ACE Music → Configure**.

Use `acemusic_get_capabilities` to check supported operations. For a new song, call `acemusic_generate_music` with the idea, or `acemusic_generate_custom_music` with the user’s lyrics, style and title.

Save the returned task ID and use `acemusic_get_task` for status or recovery. For `partial_failed`, return the surviving track links and identify the missing result. For `submission_unknown`, stop polling, check `response.error`, and contact support with the task and trace IDs. Do not resubmit. For a cover, `acemusic_cover_audio` takes the audio ID of an owned track from a completed result.

For an image reference, call `acemusic_upload_asset` with `type: "image"` and the image URL. Query the import's task until complete, then pass `response.data.id` and `response.data.type` as `asset_id` and `asset_type` to v1.1 `acemusic_generate_music`. Reuse the same asset ID while available; re-import the original image only after expiration and use the new ID.

For a mashup, send two or three distinct, compatible owned track IDs, lyrics and style to `acemusic_mashup_audio`. Use optional integer `style_influence` (1–100, default 80) on v1.1 custom generation, cover or mashup to adjust the influence of the written style.

[ACE Music service guide](https://github.com/AceDataCloud/Skills/blob/main/skills/ace-music/SKILL.md)
