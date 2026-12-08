---
name: minimax
description: Generate MiniMax video from text, reference images or audio and retrieve the original task result. Use when the user asks for a MiniMax workflow.
---

# MiniMax

Choose the action for the available input. Keep image ordering or the supplied audio reference intact; inspect model options before setting the output properties.

Start with `minimax_list_actions` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `minimax_list_models`
- `minimax_list_actions`
- `minimax_generate_video_from_text`
- `minimax_generate_video_from_images`
- `minimax_generate_video_from_audio`
- `minimax_get_task`
