"""Informational tools for Wan API."""

from core.server import mcp
from core.tool_annotations import READ


@mcp.tool(annotations=READ.model_copy(update={"title": "List Wan models"}))
async def wan_list_models() -> str:
    """List all available Wan video generation models.

    Shows models with their capabilities, supported actions, and use cases.

    Returns:
        Table of all models with descriptions and constraints.
    """
    return """Available Wan Models:

| Model            | Action       | Description                              | Use Case                     |
|------------------|--------------|------------------------------------------|------------------------------|
| wan2.6-t2v       | text2video   | Text-to-video generation                 | Create video from text only  |
| wan2.6-i2v       | image2video  | Standard image-to-video                  | Animate an image             |
| wan2.6-r2v       | image2video  | Reference video-to-video                 | Character/timbre extraction  |
| wan2.6-i2v-flash | image2video  | Fast image-to-video                      | Quick image animation        |
| wan3.0-video     | text2video   | Video generation with optional media     | Advanced video generation    |
| happywan | all-in-one | Text, frames, references, editing and extension | Use wan_generate_video_all_in_one with model=happywan; 2–45s or -1 |
| happywan-prime | all-in-one | HappyWan accelerated, editing and extension | 2–45s or -1 |
| wan3.0-video-prime | all-in-one | Wan 3 accelerated, text/frames/media | 2–30s or -1 |

Use wan_generate_video_all_in_one for these 720P (default) or 1080P models:

| Model | Input | Duration |
| --- | --- | --- |
| wan2.7-t2v | Prompt, optional audio_url | 2–15s |
| wan2.7-i2v | One first_frame or first_clip; optional last_frame; driving_audio with first_frame only | 2–15s |
| wan2.7-r2v | Prompt and 1–5 reference images/videos; optional first_frame; optional reference_voice on individual references | 2–15s, or 2–10s with video references |
| wan2.7-videoedit | One video, up to 4 reference images; audio_setting=origin keeps the source audio | Omit or use 0 to keep source length; 2–10s to trim |
| wan2.6-r2v-flash | Prompt and 1–5 reference images/videos (up to 3 videos); audio enables the sound tier | 2–10s |

Legacy Model Constraints:
- wan2.6-t2v can ONLY be used with action=text2video (no image input)
- wan2.6-i2v, wan2.6-r2v, wan2.6-i2v-flash can ONLY be used with action=image2video (requires image_url)
- wan2.6-r2v supports reference_video_urls for character/timbre extraction
- wan2.6-i2v-flash is optimized for speed with slightly lower quality
- wan3.0-video supports optional media inputs and aspect-ratio selection

Recommended: wan2.6-t2v for text-only, wan2.6-i2v for image animation.
"""


@mcp.tool(annotations=READ.model_copy(update={"title": "List Wan video resolutions"}))
async def wan_list_resolutions() -> str:
    """List all available resolutions for Wan video generation.

    Shows resolution options with their quality and use cases.

    Returns:
        Table of resolutions with descriptions.
    """
    return """Available Wan Resolutions:

| Resolution | Description      | Use Case                        |
|------------|------------------|---------------------------------|
| 480P       | Standard         | Draft previews, fast generation |
| 720P       | HD (default)     | General use, social media       |
| 1080P      | Full HD          | High quality, professional      |

Wan 2.7 and Wan 2.6 Reference Flash use 720P or 1080P. See wan_list_models for model-specific duration and media constraints.

Recommended: 720P for most content, 1080P for final output.
"""


@mcp.tool(annotations=READ.model_copy(update={"title": "List Wan actions"}))
async def wan_list_actions() -> str:
    """List all available Wan API actions and corresponding tools.

    Reference guide for what each action does and which tool to use.

    Returns:
        Categorized list of all actions and their corresponding tools.
    """
    return """Available Wan Actions and Tools:

Video Generation:
- wan_generate_video: Create video from text prompt (wan2.6-t2v or wan3.0-video)
- wan_generate_video_from_image: Create video from reference image (wan2.6-i2v/r2v/i2v-flash)
- wan_generate_video_all_in_one: Create or edit video with Wan 2.7, Wan 2.6 Reference Flash, Wan 3 or HappyWan

Task Management:
- wan_get_task: Check status of a single generation
- wan_get_tasks_batch: Check status of multiple generations

Information:
- wan_list_models: Show available models and constraints
- wan_list_resolutions: Show available resolutions
- wan_list_actions: Show this action reference (you are here)

Workflow Examples:
1. Text to video: wan_generate_video -> wan_get_task
2. Image to video: wan_generate_video_from_image(image_url=...) -> wan_get_task
3. Fast preview: wan_generate_video_from_image(model="wan2.6-i2v-flash") -> wan_get_task
4. With audio: wan_generate_video(audio=true) -> wan_get_task
5. Character transfer: wan_generate_video_from_image(model="wan2.6-r2v", reference_video_urls=...) -> wan_get_task

Tips:
- Use descriptive prompts with motion and style keywords
- Enable prompt_extend=true for AI-enhanced prompts
- Use audio=true to generate video with sound
- wan2.6-i2v-flash is faster but lower quality than wan2.6-i2v
- Video generation typically takes 2-5 minutes
"""
