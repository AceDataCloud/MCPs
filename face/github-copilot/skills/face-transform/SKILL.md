---
name: face-transform
description: Analyze or transform a supplied face image with landmark detection, portrait effects, face swap and cartoon rendering. Use when the user asks for a Face Transform workflow.
---

# Face Transform

Inspect the guide, then choose the single operation requested. Confirm the input image URL and any reference image. Return the resulting image link or landmark data that the selected operation actually reports.

Start with `face_get_usage_guide` for service options. Use the actual schema of the selected tool for its inputs. Media processing uses the user's Ace account when requested. Report the response for the requested operation. Retain upstream failures and pending states.

## Available tools

- `face_get_usage_guide`
- `face_detect_keypoints`
- `face_beautify`
- `face_change_age`
- `face_change_gender`
- `face_swap`
- `face_cartoonize`
- `face_detect_liveness`
