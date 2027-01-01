---
name: grok-video
description: Generate Grok video from text or animate a supplied image and retrieve the clip in Grok Build.
---

# Grok Video

Use the plugin’s `grok` MCP at `https://grok.mcp.acedata.cloud/mcp`. It uses the Ace application key saved in **Customize → Plugins → Grok Video → Configure**.

Before submitting, use `grok_list_models` to check input support and compare the price for the requested duration. The default `grok-imagine-video:reverse` costs 0.132 Credits per output second at every resolution. Check [current pricing](https://platform.acedata.cloud/services/cbfe0ade-0b4e-4c42-83f4-3e2d5b429545) before choosing.

Use `grok_text_to_video` with a scene description, or `grok_image_to_video` with `image_url` and any requested motion. Submit once.

Use `grok_get_task` with the original task ID, including after a timeout. Return the completed clip or the terminal error.

[Grok Video service guide](https://github.com/AceDataCloud/Skills/blob/main/skills/grok-video/SKILL.md)
