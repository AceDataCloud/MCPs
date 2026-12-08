---
name: nano-banana-image
description: Create Nano Banana images and edit them using reference images and text instructions. Use when the user asks for a Nano Banana workflow.
---

# Nano Banana

Choose generation for a new image or editing when the user supplies references. Preserve reference ordering and identify which elements should change or remain fixed.

Start with `nanobanana_list_models` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `nanobanana_list_models`
- `nanobanana_generate_image`
- `nanobanana_edit_image`
- `nanobanana_get_task`
