---
name: qwen-image
description: Generate and edit Qwen Image assets from text or image references. Use when the user asks for a Qwen Image workflow.
---

# Qwen Image

Inspect the available models and use the edit action for a source image. Keep any requested text spelling and composition explicit in the prompt.

Start with `qwen_image_list_models` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `qwen_image_list_models`
- `qwen_image_generate`
- `qwen_image_edit`
- `qwen_image_get_task`
