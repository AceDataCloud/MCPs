"""The Grok Video connector reuses the service's video and task implementations."""

from typing import Any, get_args

from mcp.server.fastmcp import FastMCP
from mcp.types import Icon

from core.tool_annotations import EXTERNAL_WRITE, READ
from core.types import GrokVideoModel
from tools.info_tools import grok_get_prompt_guide
from tools.task_tools import grok_get_task, grok_get_tasks_batch
from tools.video_tools import grok_image_to_video, grok_text_to_video


def grok_video_list_models() -> list[str]:
    """List supported Grok video model IDs without generating a video."""
    return list(get_args(GrokVideoModel))


def create_video_server(**settings: Any) -> FastMCP:
    server = FastMCP(
        "Grok Video",
        icons=[Icon(src="https://cdn.acedata.cloud/p1ge98.png", mimeType="image/png")],
        **settings,
    )
    for tool, hints, title in (
        (grok_video_list_models, READ, "List Grok video models"),
        (grok_get_prompt_guide, READ, "Get the Grok prompt guide"),
        (grok_text_to_video, EXTERNAL_WRITE, "Generate a video from text"),
        (grok_image_to_video, EXTERNAL_WRITE, "Generate a video from an image"),
        (grok_get_task, READ, "Get a Grok task result"),
        (grok_get_tasks_batch, READ, "Get multiple Grok task results"),
    ):
        server.add_tool(tool, annotations=hints.model_copy(update={"title": title}))
    return server
