---
name: wan-fixture-review
description: Create Wan video and check original task results for media-pipeline fixtures. Use when the user asks for a Wan workflow.
---

# Wan

Choose a supported resolution before submitting a prompt or starting frame. For a pipeline fixture, use the completed video and verify media properties locally before adding assertions.

Start with `wan_list_models` and `wan_list_resolutions`. Use `wan_generate_video_all_in_one` for `happywan-prime` or `wan3.0-video-prime` and follow its schema for text, frames, or reference media. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

For a saved receipt, run the [fixture checker](scripts/validate_media_fixture.py) from this skill directory. The [example](examples/finished.json) contains a synthetic completed record.

```sh
python3 scripts/validate_media_fixture.py wan example-task examples/finished.json
```

## Available tools

- `wan_list_resolutions`
- `wan_list_models`
- `wan_generate_video`
- `wan_generate_video_from_image`
- `wan_generate_video_all_in_one`
- `wan_get_task`
