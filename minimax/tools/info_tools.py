"""Informational tools for the MiniMax H3 API."""

from core.server import mcp
from core.tool_annotations import READ


@mcp.tool(annotations=READ.model_copy(update={"title": "List MiniMax models"}))
async def minimax_list_models() -> str:
    """Describe MiniMax M4 chat and H3 video models and supported inputs."""
    return """MiniMax Models

MiniMax-M4: chat with text, image and video input, reasoning, and function tools.
Use minimax_chat_completion; read choices[0].message.content, tool_calls and usage.
Chat returns a complete response, not a video task ID.

MiniMax H3 Video Model

| Model | Inputs | Duration | Ratios |
|---|---|---|---|
| MiniMax-H3 | text, image, video, and audio URLs | 4-15 seconds | 768P, 2K |

Mode inference:
- text: text-to-video
- image_url: image-guided video
- video_url: video-guided video
- audio_url: audio-guided video
"""


@mcp.tool(annotations=READ.model_copy(update={"title": "List MiniMax actions"}))
async def minimax_list_actions() -> str:
    """List MiniMax chat, video generation and task tools."""
    return """MiniMax Tools

Chat:
- minimax_chat_completion (MiniMax-M4, complete JSON response; no task polling)

Video generation:
- minimax_generate_video_from_text
- minimax_generate_video_from_images
- minimax_generate_video_from_audio
- minimax_generate_video

Tasks:
- minimax_list_tasks
- minimax_get_task
- minimax_get_tasks_batch
- minimax_delete_task

MCP generation tools default async to true and return a task_id immediately.
Call minimax_get_task with that ID until status is succeeded, failed, or cancelled.
Only present the video URL after succeeded; for failed or cancelled, inspect the error.
A task_id or HTTP 200 means submission was accepted, not that the video is ready.
Set async to false only when the client can wait for the complete result.
The HTTP API defaults async to false, unlike these MCP tools.
"""
