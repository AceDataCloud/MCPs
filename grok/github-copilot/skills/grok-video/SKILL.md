---
name: grok-video
description: Create Grok Video clips from text or a reference image and look up an existing video task. Use when the user asks for a Grok Video workflow.
---

# Grok Video

Choose text-to-video or image-to-video based on the input. Keep the image URL separate from the motion description. Check the original video task for the resulting clip.

Start with `grok_list_actions` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `grok_list_models`
- `grok_list_actions`
- `grok_text_to_video`
- `grok_image_to_video`
- `grok_get_task`
