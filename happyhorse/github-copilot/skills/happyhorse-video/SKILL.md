---
name: happyhorse-video
description: Measure first/last frame color differences in a short local loop fixture. Generate or retrieve HappyHorse video when requested.
---

# HappyHorse

Select the image workflow for an existing still frame. Describe subject motion and camera movement, then keep the returned video task ID for delivery.

Start with `happyhorse_list_models` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Looping video regression check

Use Python 3.10+ and FFmpeg with ffprobe on PATH. From this skill directory run the [offline check](scripts/check_loop_seam.py) with the [passing fixture](examples/loop.mp4) and then the [failing fixture](examples/cut.mp4). Neither test calls an API.

```sh
python3 scripts/check_loop_seam.py examples/loop.mp4 --max-mean-delta 8
```

The synthetic three-frame loop returns to its opening color. Use `examples/cut.mp4` to reproduce a high-contrast cut with a failing exit code. The checker compares decoded endpoint frames on a 64×64 RGB grid; set the threshold for the actual asset. It measures an endpoint color jump. Motion continuity and artistic quality still require playback review.

## Available tools

- `happyhorse_list_models`
- `happyhorse_generate_video`
- `happyhorse_generate_video_from_image`
- `happyhorse_get_task`
