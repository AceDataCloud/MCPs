---
name: minimax
description: Chat with MiniMax M4 or generate MiniMax video from text, reference images or audio and retrieve the original task result.
---

# MiniMax

For chat, call `minimax_chat_completion` with `model: "MiniMax-M4"` and a nonempty `messages` history, for example `[{"role":"user","content":"Reply with just the word OK."}]`. Read `choices[0].message.content` or execute returned `tool_calls`; preserve the assistant's `reasoning_content` and tool calls and append results with the matching `tool_call_id` in a `tool` message. User content accepts text, `image_url` and `video_url` parts. Use `max_completion_tokens` to bound reasoning plus final output. This tool returns complete JSON, does not support streaming and does not create a video task to poll.

For video, choose the action for the available input. Keep image ordering or the supplied audio reference intact; inspect model options before setting the output properties.

Start with `minimax_list_actions` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `minimax_chat_completion`
- `minimax_list_models`
- `minimax_list_actions`
- `minimax_generate_video_from_text`
- `minimax_generate_video_from_images`
- `minimax_generate_video_from_audio`
- `minimax_get_task`
