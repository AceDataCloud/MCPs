---
name: nano-banana-image
description: Audit local image edits against an allowed-change mask and report changes to protected pixels. Generate or edit assets with Nano Banana when requested.
---

# Nano Banana

Choose generation for a new image or editing when the user supplies references. Preserve reference ordering and identify which elements should change or remain fixed.

Start with `nanobanana_list_models` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. For asynchronous operations, return the original task ID, query that task for completion and use the final result link. Retain upstream failures and pending states.

## Generate or edit with Nano Banana 3

1. Inspect the installed schema and explicitly set `model="nano-banana-3"`; do not append `:official` or silently substitute another model. Use `nanobanana_generate_image` with a descriptive `prompt`, or `nanobanana_edit_image` with an edit instruction and at least one authorized reference in `image_urls`.
2. Choose `resolution` from `1K`, `2K`, or `4K`. For square `1:1` images these correspond to 1024, 2048, and 4096 pixels per side. For wide banners choose `4:1` or `8:1`; for tall artwork choose `1:4` or `1:8`. Ratios depend on the model. Omit the edit ratio to follow the first reference image, or use `auto` to choose from the prompt.
3. Review [current pricing](https://platform.acedata.cloud/services/44fa6ed2-1ad1-4c7e-a8bd-30002728c0d1) and account access before submitting. Nano Banana 3 currently costs 0.28 Credits per successful image at 1K/2K and 0.44 at 4K. Keep `count` within 1–4; partial results are billed only for successful images.
4. Submit once, save `task_id`, and query the same ID with `nanobanana_get_task` until terminal success or failure. Open the final image link and verify dimensions, composition and preserved reference details. Use the offline mask checker below for protected-pixel audits when applicable; it does not constrain live generation.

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
