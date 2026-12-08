---
name: fish-audio
description: Synthesize narration with Fish Audio and retrieve the result of an existing speech task. Use when the user asks for a Fish Audio workflow.
---

# Fish Audio

Check which voice and output format the narration needs. Use the saved voice ID where supplied and keep the transcript unchanged. Look up an existing task when the user needs its audio again.

Start with `fish_get_usage_guide` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `fish_get_usage_guide`
- `fish_list_models`
- `fish_get_model`
- `fish_generate_audio`
- `fish_get_task`
