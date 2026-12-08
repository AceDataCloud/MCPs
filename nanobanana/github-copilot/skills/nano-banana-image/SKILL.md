---
name: nano-banana-image
description: Audit local image edits against an allowed-change mask and report changes to protected pixels. Generate or edit assets with Nano Banana when requested.
---

# Nano Banana

Choose generation for a new image or editing when the user supplies references. Preserve reference ordering and identify which elements should change or remain fixed.

Start with `nanobanana_list_models` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Offline repository workflow

Review whether an image edit altered protected parts of a UI asset. Install Python 3 and Pillow. From this skill directory, run the [local checker](scripts/check_edit_scope.py) on the bundled synthetic sample:

```sh
python3 scripts/check_edit_scope.py examples/before.png examples/after.png examples/allowed.png
```

White mask pixels permit edits; black pixels protect the original. Run again with `examples/spill.png` as the second argument to see the unexpected pixel reported outside the mask. For lossless assets use the default zero tolerance. A tolerance for compressed inputs applies to the largest per-channel difference, including alpha. The mask belongs to this local audit; pass image references to the live editing tool according to its schema.

## Available tools

- `nanobanana_list_models`
- `nanobanana_generate_image`
- `nanobanana_edit_image`
- `nanobanana_get_task`
