---
name: happyhorse-video
description: Create HappyHorse video from a prompt or source image and retrieve the original clip. Use when the user asks for a HappyHorse workflow.
---

# HappyHorse

Select the image workflow for an existing still frame. Describe subject motion and camera movement, then keep the returned video task ID for delivery.

Start with `happyhorse_list_models` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `happyhorse_list_models`
- `happyhorse_generate_video`
- `happyhorse_generate_video_from_image`
- `happyhorse_get_task`
