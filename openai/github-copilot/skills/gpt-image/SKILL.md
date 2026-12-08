---
name: gpt-image
description: Generate or edit images with GPT Image and retrieve results by the original task ID. Use when the user asks for a GPT Image workflow.
---

# GPT Image

For an edit, start with the supplied image and describe the change. For a new image, select supported dimensions and quality from the tool schema. Return the image for the selected task.

Start with `openai_list_image_models` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `openai_list_image_models`
- `openai_generate_image`
- `openai_edit_image`
- `openai_get_task`
