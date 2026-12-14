---
name: gpt-image
description: Preflight transparent UI icons for visible content and edge padding. Generate or edit source assets with GPT Image when requested.
---

# GPT Image

For an edit, start with the supplied image and describe the change. For a new image, select supported dimensions and quality from the tool schema. Return the image for the selected task.

Start with `openai_list_image_models` for currently published service options. Generation and editing default to `gpt-image-2`; preserve the exact selected public model ID and any `:reverse` or `:official` suffix. Use the actual schema of the selected tool for its inputs, rather than a retired model from an older workflow. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Offline repository workflow

Validate a UI icon before bundling it into a theme or icon set. Install Python 3 and Pillow. From this skill directory, run the [local checker](scripts/check_icon.py) on the bundled synthetic sample:

```sh
python3 scripts/check_icon.py examples/glyph.png --min-padding 4
```

The bundled glyph has four transparent pixels on every edge. Repeat with `--min-padding 5` to reproduce an icon that would be clipped by the safe-area rule. The checker reports the visible bounding box and four edge margins. It also rejects blank or fully opaque assets.

## Available tools

- `openai_list_image_models`
- `openai_generate_image`
- `openai_edit_image`
- `openai_get_task`
