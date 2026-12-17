"""Informational tools for Grok Imagine API."""

from typing import get_args

from mcp.types import ToolAnnotations

from core.server import mcp
from core.types import DEFAULT_CHAT_MODEL, DEFAULT_MODEL, GrokChatModel, GrokVideoModel


@mcp.tool(annotations=ToolAnnotations(title="List Grok models"))
async def grok_list_models() -> str:
    """List all available Grok models (chat + video) and their capabilities.

    Shows the chat models and the Grok Imagine video models with their features
    and input rules. Use this to understand which model to choose.

    Returns:
        Tables of all models with their capabilities.
    """
    chat_models = "\n".join(f"- {model}" for model in get_args(GrokChatModel))
    video_models = "\n".join(f"- {model}" for model in get_args(GrokVideoModel))
    return (
        (
            f"Available Grok Chat Models (grok_chat_completions, default {DEFAULT_CHAT_MODEL}):\n"
            f"{chat_models}\n\n"
            f"Available Grok Imagine Video Models (default {DEFAULT_MODEL}):\n{video_models}\n\n"
            "grok-imagine-video-1.5:official is image-to-video only; other listed models "
            "support both text-to-video and image-to-video.\n\n"
        )
        + """Usage:
- grok_chat_completions: chat/reason/vision/tool-calling with the chat models
- grok_text_to_video: any model EXCEPT grok-imagine-video-1.5:official (that one is image-only)
- grok_image_to_video: any video model; grok-imagine-video-1.5:official requires an input image

Aspect Ratios:
- 16:9: Landscape/widescreen (default)
- 9:16: Portrait/vertical (social media stories)
- 1:1: Square
- 4:3, 3:4, 3:2, 2:3: Other standard ratios

Resolution Options: 480p (default), 720p, 1080p

Duration and billing (default 6 seconds):
- grok-imagine-video-1.5-fast:reverse: 6-30 seconds. Per clip: 0.77 Credits for 6-10s, 1.97 for 11-20s, and 3.06 for 21-30s, regardless of resolution.
- grok-imagine-video:reverse: 1-15 seconds, at 0.126 Credits per output second, regardless of resolution.
- Official models: 1-15 seconds, billed per output second at a rate that depends on resolution.
- Check current pricing: https://platform.acedata.cloud/services/cbfe0ade-0b4e-4c42-83f4-3e2d5b429545
"""
    )


@mcp.tool(annotations=ToolAnnotations(title="List Grok actions"))
async def grok_list_actions() -> str:
    """List all available Grok Imagine tools and workflows.

    Reference guide for what each tool does and how they fit together.

    Returns:
        Categorized list of all tools and example workflows.
    """
    # Last updated: 2026-06-13
    return """Available Grok Tools:

Chat:
- grok_chat_completions: Chat / reasoning / vision / tool-calling with Grok chat models

Video Generation:
- grok_text_to_video: Create video from a text prompt (any model except grok-imagine-video-1.5:official)
- grok_image_to_video: Create video from an input image (+ optional prompt)

Task Management:
- grok_get_task: Check status of a single video generation
- grok_get_tasks_batch: Check status of multiple generations at once

Information:
- grok_list_models: Show available models and their capabilities
- grok_list_actions: Show this action reference (you are here)
- grok_get_prompt_guide: Get tips for writing effective video prompts

Workflow Examples:
1. Text to video: grok_text_to_video → grok_get_task (poll until succeeded)
2. Image to video: grok_image_to_video → grok_get_task (poll until succeeded)

API Response States:
- pending/processing: Video is being generated
- succeeded: Generation complete, video URL available
- failed: Generation failed (check error message)

Tips:
- Generation typically takes ~30 seconds to a few minutes
- Use callback_url for async notifications
- Use grok_list_models to compare billing by model and duration before submitting.
"""


@mcp.tool(annotations=ToolAnnotations(title="Get the Grok prompt guide"))
async def grok_get_prompt_guide() -> str:
    """Get guidance on writing effective prompts for Grok Imagine video generation.

    Shows how to structure prompts for best video generation results.

    Returns:
        Complete guide with prompt structure, examples, and tips.
    """
    # Last updated: 2026-06-13
    return """Grok Imagine Prompt Writing Guide:

## Prompt Structure

A good video prompt should include:
1. **Subject**: What/who is in the video
2. **Action**: What is happening or moving
3. **Setting**: Where the scene takes place
4. **Camera**: Camera movement or angle
5. **Lighting**: Time of day, lighting style
6. **Style**: Visual style or mood

## Example Prompts by Category

**Product/Commercial:**
"A white ceramic coffee mug on a glossy marble countertop, steam rising gently, soft morning sunlight streaming through a window, shallow depth of field, commercial style"

**Nature/Landscape:**
"Cinematic drone shot slowly ascending over a misty forest at sunrise, golden rays filtering through the trees, documentary style"

**Portrait/People:**
"Close-up of a young woman with curly hair, she turns to look at the camera and smiles warmly, natural lighting, shallow depth of field"

**Action/Movement:**
"A red sports car drifting around a corner on a mountain road, dust and smoke trailing behind, tracking shot following the car, cinematic lighting"

## Camera Movement Keywords
- Static: Fixed camera, no movement
- Pan / Tilt: Camera rotates horizontally / vertically
- Zoom in/out: Changes focal length
- Tracking/Following: Camera moves with subject
- Dolly: Camera moves forward/backward
- Aerial/Drone: Camera moves from above
- Handheld: Slightly shaky, documentary feel

## Lighting Keywords
- Golden hour: Warm sunset/sunrise light
- Blue hour: Cool, moody twilight
- High key: Bright, minimal shadows
- Low key: Dark, dramatic shadows
- Backlit / Rim lighting: Light from behind / around subject
- Natural / Studio lighting

## Image-to-Video Tips
- Describe the MOTION you want, since the image already defines the scene
- Keep motion plausible for the subject (e.g. hair/clothes moving, camera drift)
- Use reference_image_urls to steer style without changing the main subject

## Tips for Best Results
1. Be specific but not overly complex
2. Describe motion and change, not just static scenes
3. Include camera movement for dynamic videos
4. Specify lighting conditions
5. Match aspect ratio to your intended use (16:9 landscape, 9:16 vertical)
6. Compare model and duration costs with grok_list_models. Changing resolution does not lower :reverse pricing.
"""
