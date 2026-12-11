---
name: nano-banana
description: Generate Nano Banana images or edit and combine reference images in Grok Build.
---

# Nano Banana

Use the plugin’s `nanobanana` MCP at `https://nanobanana.mcp.acedata.cloud/mcp`. It uses the Ace application key saved in **Customize → Plugins → Nano Banana → Configure**.

Use `nanobanana_list_models` to choose a model for the requested output. Call `nanobanana_generate_image` for text-to-image. For edits or composites, pass the instructions and the reference images in `image_urls` to `nanobanana_edit_image`.

For Nano Banana 3, set `model="nano-banana-3"` explicitly on generation or editing; there is no `nano-banana-3:official` alias. Choose `resolution` from `1K`, `2K`, `4K`, or `8K` (8K is exclusive to Nano Banana 3). Use `aspect_ratio="4:1"` or `"8:1"` for banners, or `"1:4"` or `"1:8"` for tall images. Available ratios depend on the model. Omit the edit ratio to follow the first reference image, or use `auto` to choose from the prompt. Keep the edit instruction and at least one authorized reference in `image_urls`.

Check [current pricing](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1) before submitting: Nano Banana 3 currently costs 0.28 Credits per successful image at 1K/2K, 0.44 at 4K, and 0.71 at 8K. For transparent PNG assets pass `background="transparent"` to either image tool. For aligned raster layers pass `layers=true`, `count=1`, and background omitted, `auto`, or `opaque`; do not combine layers with `transparent`. One successful layer set is billed once at the chosen resolution. Submit once and pass the original task ID to `nanobanana_get_task` until terminal success or failure. On success, open the completed task's `response.data[]` image links and check the output dimensions and requested edits. For layers, stack assets by ascending `z_index`: 0 is the opaque base with occluded regions filled, followed by same-canvas transparent foreground PNGs. Verify alignment and Alpha channels; a submitted or pending task is not a finished image.

[Nano Banana service guide](https://github.com/AceDataCloud/Skills/blob/main/skills/nano-banana-image/SKILL.md)
