---
name: wan
description: Create Wan video from a scene description or animate a supplied first frame in Grok Build.
---

# Wan

Use the plugin’s `wan` MCP at `https://wan.mcp.acedata.cloud/mcp`. It uses the Ace application key saved in **Customize → Plugins → Wan → Configure**.

Check `wan_list_models` for supported inputs and resolutions. Use `wan_generate_video` for a scene description. For a first-frame image, use `wan_generate_video_from_image` with `image_url` and a prompt describing the motion.

For Wan 3 or HappyWan, use `wan_generate_video_all_in_one` with a nonempty `prompt` or `media` and the exact `model`: `wan3.0-video`, `wan3.0-video-prime`, `happywan` or `happywan-prime`. Wan 3 accepts 2–30 seconds, HappyWan 2–45 seconds; both accept `duration: -1`. For HappyWan editing, supply a reference video in `media`, `reference_task_type: "edit"`, `ratio: "adaptive"` and `duration: -1`; for extension choose `"extend"` with the reference video and adaptive ratio. Do not send `seed`, `file` or `link` media to HappyWan. Keep first/last frames separate from reference media. HappyWan can return a final frame with `return_last_frame: true` and MOV with `output_format: "mov"`.

For Wan 2.7 or Wan 2.6 Reference Flash, use `wan_generate_video_all_in_one` at 720P or 1080P. For `wan2.7-t2v` give a prompt and no media. For `wan2.7-i2v` send `media` with a `first_frame` or `first_clip`. For `wan2.7-r2v` or `wan2.6-r2v-flash`, send a prompt and typed image/video references; use `wan_list_models` for the count and duration limits. To edit, use `wan2.7-videoedit` with one `video` item; omit duration or set it to `0` to keep the source length. Use `audio_setting: "origin"` to retain its sound.

If the tool returns a task ID, keep it and query `wan_get_task` until the operation finishes. Read the completed video at `response.data.video_url` and optional final frame at `response.data.last_frame_url`; inspect errors instead of presenting a pending result as success. Return the resulting video link or the task error.

[Wan video guide](https://platform.acedata.cloud/documents/wan-videos?lang=en)
