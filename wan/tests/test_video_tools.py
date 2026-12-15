"""Unit tests for video tools."""

import json

import pytest

from core.server import mcp
from core.types import MediaItem
from tools import video_tools


def test_wan_reference_video_schema_requires_url_array():
    """Reference videos must be represented as an array, not a joined string."""
    tool = next(
        tool
        for tool in mcp._tool_manager.list_tools()
        if tool.name == "wan_generate_video_from_image"
    )
    reference_schema = tool.parameters["properties"]["reference_video_urls"]

    assert reference_schema["anyOf"] == [
        {"items": {"type": "string"}, "minItems": 1, "type": "array"},
        {"type": "null"},
    ]
    assert "never join URLs with commas" in reference_schema["description"]
    assert "never JSON-stringify the array" in reference_schema["description"]


@pytest.mark.asyncio
async def test_wan_forwards_reference_video_array(monkeypatch):
    """Reference video URLs must remain an array in the API payload."""
    captured_payload: dict[str, object] = {}

    async def mock_generate_video(**kwargs):
        captured_payload.update(kwargs)
        return {"task_id": "task-123"}

    monkeypatch.setattr(video_tools.client, "generate_video", mock_generate_video)
    references = [
        " https://example.com/reference-one.mp4 ",
        "https://example.com/reference-two.mp4",
        " ",
    ]

    response = await video_tools.wan_generate_video_from_image(
        prompt="Keep the same character appearance.",
        image_url="https://example.com/start.png",
        model="wan2.6-r2v",
        reference_video_urls=references,
    )

    assert captured_payload["reference_video_urls"] == [
        "https://example.com/reference-one.mp4",
        "https://example.com/reference-two.mp4",
    ]
    assert json.loads(response)["task_id"] == "task-123"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("legacy_value", "expected"),
    [
        (
            "https://example.com/reference-one.mp4, https://example.com/reference-two.mp4",
            [
                "https://example.com/reference-one.mp4",
                "https://example.com/reference-two.mp4",
            ],
        ),
        (
            "https://example.com/reference.mp4?signature=part-one,part-two",
            ["https://example.com/reference.mp4?signature=part-one,part-two"],
        ),
    ],
)
async def test_wan_normalizes_legacy_comma_separated_references(
    monkeypatch, legacy_value, expected
):
    """FastMCP keeps legacy comma strings compatible but sends API arrays."""
    captured_payload: dict[str, object] = {}

    async def mock_generate_video(**kwargs):
        captured_payload.update(kwargs)
        return {"task_id": "task-legacy"}

    monkeypatch.setattr(video_tools.client, "generate_video", mock_generate_video)
    tool = next(
        tool
        for tool in mcp._tool_manager.list_tools()
        if tool.name == "wan_generate_video_from_image"
    )

    await tool.run(
        {
            "prompt": "Keep the same character appearance.",
            "image_url": "https://example.com/start.png",
            "model": "wan2.6-r2v",
            "reference_video_urls": legacy_value,
        }
    )

    assert captured_payload["reference_video_urls"] == expected


@pytest.mark.asyncio
async def test_wan3_media_parameters_are_forwarded(monkeypatch):
    """Wan 3 parameters must be represented in the API payload."""
    captured_payload: dict[str, object] = {}

    async def mock_generate_video(**kwargs):
        captured_payload.update(kwargs)
        return {"task_id": "task-wan3"}

    monkeypatch.setattr(video_tools.client, "generate_video", mock_generate_video)

    await video_tools.wan_generate_video(
        model="wan3.0-video",
        prompt="Animate the supplied first frame.",
        duration=30,
        media=[MediaItem(type="first_frame", url="https://example.com/frame.png")],
        ratio="16:9",
        seed=42,
        watermark=True,
    )

    assert captured_payload == {
        "action": "text2video",
        "model": "wan3.0-video",
        "prompt": "Animate the supplied first frame.",
        "resolution": "720P",
        "audio": False,
        "prompt_extend": False,
        "duration": 30,
        "media": [{"type": "first_frame", "url": "https://example.com/frame.png"}],
        "ratio": "16:9",
        "seed": 42,
        "watermark": True,
    }


@pytest.mark.asyncio
async def test_wan3_all_in_one_omits_absent_media(monkeypatch):
    """Optional media should be omitted from the API payload when absent."""
    captured_payload: dict[str, object] = {}

    async def mock_generate_video(**kwargs):
        captured_payload.update(kwargs)
        return {"task_id": "task-wan3"}

    monkeypatch.setattr(video_tools.client, "generate_video", mock_generate_video)

    await video_tools.wan_generate_video_all_in_one(prompt="Generate from text only.", media=None)

    assert "media" not in captured_payload


async def test_text_to_video_forwards_shot_type_through_mcp_schema():
    from unittest.mock import AsyncMock, patch

    from core.server import mcp

    with patch(
        "tools.video_tools.client.generate_video", new=AsyncMock(return_value={"task_id": "t"})
    ) as call:
        await mcp.call_tool("wan_generate_video", {"prompt": "Two scenes", "shot_type": "multi"})
    assert call.await_args.kwargs["action"] == "text2video"
    assert call.await_args.kwargs["shot_type"] == "multi"


@pytest.mark.parametrize("model", ["happywan", "happywan-prime"])
async def test_happywan_all_in_one_dispatch(monkeypatch, model):
    from unittest.mock import AsyncMock

    from tools import video_tools

    generate = AsyncMock(return_value={"task_id": "test-task"})
    monkeypatch.setattr(video_tools.client, "generate_video", generate)
    await video_tools.wan_generate_video_all_in_one(
        model=model, duration=45, prompt="boat", output_format="mov", return_last_frame=True
    )
    assert generate.await_args.kwargs["model"] == model
    assert generate.await_args.kwargs["duration"] == 45
    assert generate.await_args.kwargs["output_format"] == "mov"
    assert generate.await_args.kwargs["return_last_frame"] is True


@pytest.mark.parametrize(
    ("model", "options", "expected"),
    [
        (
            "wan2.7-t2v",
            {"prompt": "A boat", "audio_url": "https://example.com/ocean.mp3"},
            {"prompt": "A boat", "audio_url": "https://example.com/ocean.mp3"},
        ),
        (
            "wan2.7-i2v",
            {"media": [{"type": "first_clip", "url": "https://example.com/intro.mp4"}]},
            {},
        ),
        (
            "wan2.7-r2v",
            {
                "prompt": "A boat",
                "media": [
                    {
                        "type": "reference_image",
                        "url": "https://example.com/frame.jpg",
                        "reference_voice": "https://example.com/voice.mp3",
                    }
                ],
                "duration": 15,
            },
            {"prompt": "A boat", "duration": 15},
        ),
        (
            "wan2.6-r2v-flash",
            {
                "prompt": "A boat",
                "media": [{"type": "reference_video", "url": "https://example.com/intro.mp4"}],
                "audio": True,
            },
            {"prompt": "A boat", "audio": True},
        ),
        (
            "wan2.7-videoedit",
            {
                "media": [{"type": "video", "url": "https://example.com/intro.mp4"}],
                "duration": 0,
                "audio_setting": "origin",
            },
            {"duration": 0, "audio_setting": "origin"},
        ),
        (
            "wan2.7-videoedit",
            {"media": [{"type": "video", "url": "https://example.com/intro.mp4"}]},
            {},
        ),
    ],
)
async def test_new_models_forward_model_specific_payload(monkeypatch, model, options, expected):
    from unittest.mock import AsyncMock

    request = AsyncMock(return_value={"task_id": "test-task"})
    monkeypatch.setattr(video_tools.client, "request", request)
    await mcp.call_tool("wan_generate_video_all_in_one", {"model": model, **options})
    payload = {"model": model, "resolution": "720P", "watermark": False, "async": True, **expected}
    if "media" in options:
        payload["media"] = options["media"]
    request.assert_awaited_once_with("/wan/videos", payload)


@pytest.mark.parametrize(
    ("model", "options", "message"),
    [
        ("wan2.7-t2v", {"prompt": "   "}, "requires a prompt"),
        ("wan2.7-t2v", {"prompt": "A boat", "resolution": "480P"}, "requires resolution"),
        ("wan2.7-t2v", {"prompt": "A boat", "duration": 0}, "duration must be"),
        (
            "wan2.7-i2v",
            {"media": [{"type": "last_frame", "url": "https://example.com/end.jpg"}]},
            "one first_frame",
        ),
        (
            "wan2.7-r2v",
            {
                "prompt": "A boat",
                "duration": 11,
                "media": [{"type": "reference_video", "url": "https://example.com/intro.mp4"}],
            },
            "duration must be",
        ),
        (
            "wan2.6-r2v-flash",
            {
                "prompt": "A boat",
                "media": [{"type": "reference_video", "url": "https://example.com/intro.mp4"}] * 4,
            },
            "at most three",
        ),
        (
            "wan2.7-videoedit",
            {"media": [{"type": "reference_video", "url": "https://example.com/intro.mp4"}]},
            "one video",
        ),
        ("wan3.0-video", {"prompt": "A boat", "duration": 0}, "duration must be"),
    ],
)
async def test_model_constraints_fail_before_submission(monkeypatch, model, options, message):
    from unittest.mock import AsyncMock

    request = AsyncMock()
    monkeypatch.setattr(video_tools.client, "request", request)
    with pytest.raises(Exception, match=message):
        await mcp.call_tool("wan_generate_video_all_in_one", {"model": model, **options})
    request.assert_not_awaited()
