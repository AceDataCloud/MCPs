---
name: kling
description: Generate Kling video from text, images or storyboards, extend an existing clip and check its task. Use when the user asks for a Kling workflow.
---

# Kling

Select the action for one clip, an extension or a storyboard. Keep shot order for storyboards and the original clip reference for extensions. Retrieve the returned clip using its task ID.

Start with `kling_list_actions` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `kling_list_models`
- `kling_list_actions`
- `kling_generate_video`
- `kling_generate_video_from_image`
- `kling_extend_video`
- `kling_generate_storyboard`
- `kling_get_task`
