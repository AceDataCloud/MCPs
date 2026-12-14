---
name: minimax-h3
description: Chat with MiniMax M4 or generate MiniMax H3 video and retrieve the finished video in Grok Build.
---

# MiniMax

Use the plugin’s `minimax` MCP at `https://minimax.mcp.acedata.cloud/mcp`. It uses the Ace application key saved in **Customize → Plugins → MiniMax → Configure**.

For chat or analysis, call `minimax_chat_completion` with `model: "MiniMax-M4"` and `messages: [{"role":"user","content":"Reply with just the word OK."}]`. Read the reply from `choices[0].message.content`; chat returns complete JSON and must not be sent to the video task tools. Set `max_completion_tokens` to bound reasoning plus final output. User content can contain text, `image_url` and `video_url` parts. Execute returned function `tool_calls` in the application, retain the assistant message including `reasoning_content`, and append each result as a `tool` message with the matching `tool_call_id` before continuing. Streaming is not supported by this MCP tool.

Use `minimax_list_models` to check supported inputs. Call `minimax_generate_video_from_text` for a text-only scene. For reference images, call `minimax_generate_video_from_images` with `image_urls` and the prompt; a single image supplies the first frame.

Keep the returned task ID and check it with `minimax_get_task`. When finished, share the video link or the reported error.

[MiniMax service guide](https://github.com/AceDataCloud/Skills/blob/main/skills/minimax-video/SKILL.md)
