"""Informational tools for Kling API."""

from core.server import mcp
from core.tool_annotations import READ


@mcp.tool(annotations=READ.model_copy(update={"title": "List Kling models"}))
async def kling_list_models() -> str:
    """List all available Kling models for video generation.

    Shows all available model options with their capabilities and use cases.
    Use this to understand which model to choose for your video.

    Returns:
        Table of all models with their descriptions and use cases.
    """
    # Last updated: 2026-05-04
    return """Available Kling Models:

| Model              | Description          | Use Case                              |
|--------------------|----------------------|---------------------------------------|
| kling-v1           | First generation     | Basic video generation                |
| kling-v1-6         | V1 extended          | Improved quality over v1              |
| kling-v2-master    | V2 master (default)  | High-quality, balanced performance    |
| kling-v2-1-master  | V2.1 master          | Enhanced quality and consistency      |
| kling-v2-5-turbo   | V2.5 turbo           | Faster generation, good quality       |
| kling-v2-6         | V2.6                 | Latest V2 generation improvements     |
| kling-v3-turbo     | V3 Turbo, native audio | 720p/1080p, integer 3–15 seconds |
| kling-v3           | V3                   | Next-gen quality, supports 4K mode    |
| kling-v3-omni      | V3 Omni              | V3 with expanded capabilities, 4K     |
| kling-o1           | Kling O1             | Omni image/video reference generation |

Recommended: kling-v2-master for most video content, kling-v2-5-turbo for faster results.
"""


@mcp.tool(annotations=READ.model_copy(update={"title": "List Kling actions"}))
async def kling_list_actions() -> str:
    """List all available Kling API actions and corresponding tools.

    Reference guide for what each action does and which tool to use.
    Helpful for understanding the full capabilities of the Kling MCP.

    Returns:
        Categorized list of all actions and their corresponding tools.
    """
    # Last updated: 2026-07-31
    return """Available Kling Actions and Tools:

Video Generation:
- kling_generate_turbo_video: Typed Turbo generation; native audio included
- kling_generate_storyboard: V3/V3 Omni multishot generation

Commerce:
- kling_apparel_video: Apparel demonstration
- kling_goods_studio: Product studio video
- kling_video_commerce: Creator or product voiceover
- kling_virtual_try_on: Try-on images

- kling_generate_video: Create video from a text prompt (text2video)
- kling_generate_video_from_image: Create video using reference images (image2video)
- kling_extend_video: Extend an existing video by its ID

Motion Transfer:
- kling_generate_motion: Transfer motion from a reference video to a character image

Lip-sync & Talking-Photo:
- kling_lip_sync: Synchronize lip movements to match audio or TTS text
- kling_talking_photo: Animate a portrait photo to match an audio track

Assets:
- kling_manage_elements: List presets and manage platform element IDs; custom creation is unavailable
- kling_manage_voices: Create or manage platform voice IDs
- kling_generate_with_assets: Use owned element or specified-voice references

Task Management:
- kling_get_task: Check status of a single generation
- kling_get_tasks_batch: Check status of multiple generations

Information:
- kling_list_models: Show available models
- kling_list_actions: Show this action reference (you are here)

Workflow Examples:
1. Quick video: kling_generate_video -> kling_get_task
2. Image to video: kling_generate_video_from_image -> kling_get_task
3. Long video: kling_generate_video -> kling_extend_video (repeat) -> kling_get_task
4. Motion transfer: kling_generate_motion -> kling_get_task
5. Lip-sync dubbing: kling_lip_sync(mode='audio2video') -> kling_get_task
6. Talking avatar: kling_talking_photo -> kling_get_task

Tips:
- Use descriptive prompts for better results
- Include motion descriptions: "walking", "flying", "zooming in"
- Specify style: "cinematic", "realistic", "artistic"
- Use negative_prompt to avoid unwanted content
- Use mode='pro' for higher quality at the cost of speed
- Use mode='4k' for native 4K output (kling-v3 and kling-v3-omni only; not compatible with motion control)
- Video generation takes 1-2 minutes typically
- Use callback_url for async processing in production
"""
