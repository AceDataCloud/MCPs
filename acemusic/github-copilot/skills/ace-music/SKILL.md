---
name: ace-music
description: Generate ACE Music songs and lyrics, create covers or mashups, manage reference assets and retrieve original tasks. Use when the user asks for a ACE Music workflow.
---

# ACE Music

Inspect the available actions before choosing a song, lyrics, cover or mashup workflow. Carry the original reference asset and task IDs between steps. When another result is already in progress, use its original task instead of resubmitting.

Start with `acemusic_get_capabilities` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Available tools

- `acemusic_list_models`
- `acemusic_get_capabilities`
- `acemusic_generate_music`
- `acemusic_generate_custom_music`
- `acemusic_generate_lyrics`
- `acemusic_upload_audio`
- `acemusic_cover_audio`
- `acemusic_mashup_audio`
- `acemusic_get_task`
- `acemusic_get_tasks_batch`
- `acemusic_list_tasks`
- `acemusic_upload_asset`
- `acemusic_get_asset`
- `acemusic_list_assets`
