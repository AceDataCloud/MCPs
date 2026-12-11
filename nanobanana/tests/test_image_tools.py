"""Unit tests for NanoBanana image tools."""

import json

import pytest
from mcp.server.fastmcp.exceptions import ToolError

from core.server import mcp
from tools import image_tools


@pytest.mark.asyncio
async def test_generate_image_forwards_count_and_callback(monkeypatch, mock_image_response):
    captured_payload: dict[str, object] = {}

    async def mock_generate_image_async(**kwargs):
        captured_payload.update(kwargs)
        return mock_image_response

    monkeypatch.setattr(image_tools.client, "generate_image_async", mock_generate_image_async)

    response = await image_tools.nanobanana_generate_image(
        prompt="test",
        count=2,
        callback_url="https://example.com/callback",
    )

    assert captured_payload["count"] == 2
    assert captured_payload["callback_url"] == "https://example.com/callback"
    assert json.loads(response)["task_id"] == "test-task-123"
    assert "background" not in captured_payload
    assert "layers" not in captured_payload


@pytest.mark.asyncio
@pytest.mark.parametrize("aspect_ratio", ["auto", "21:9", "5:4", "4:5", "1:4", "4:1", "1:8", "8:1"])
@pytest.mark.parametrize("tool_name", ["nanobanana_generate_image", "nanobanana_edit_image"])
async def test_dispatch_forwards_nano_banana_3_aspect_ratios(monkeypatch, aspect_ratio, tool_name):
    captured_payload: dict[str, object] = {}

    async def mock_request(endpoint, payload):
        assert endpoint == "/nano-banana/images"
        captured_payload.update(payload)
        return {"task_id": "test-task-123"}

    monkeypatch.setattr(image_tools.client, "request", mock_request)
    arguments = {
        "prompt": "A ceramic vase",
        "model": "nano-banana-3",
        "aspect_ratio": aspect_ratio,
        "resolution": "2K",
        "count": 1,
        "callback_url": "https://example.com/callback",
    }
    if tool_name == "nanobanana_edit_image":
        arguments["image_urls"] = ["https://example.com/vase.png"]
    await mcp.call_tool(tool_name, arguments)

    assert captured_payload == {
        **arguments,
        "action": "edit" if tool_name == "nanobanana_edit_image" else "generate",
    }


@pytest.mark.asyncio
@pytest.mark.parametrize("tool_name", ["nanobanana_generate_image", "nanobanana_edit_image"])
async def test_dispatch_rejects_unknown_aspect_ratio(monkeypatch, tool_name):
    async def unexpected_request(*_args, **_kwargs):
        pytest.fail("An unsupported ratio must not reach the API")

    monkeypatch.setattr(image_tools.client, "request", unexpected_request)
    arguments = {"prompt": "test", "model": "nano-banana-3", "aspect_ratio": "100:1"}
    if tool_name == "nanobanana_edit_image":
        arguments["image_urls"] = ["https://example.com/image.png"]
    with pytest.raises(ToolError):
        await mcp.call_tool(tool_name, arguments)


@pytest.mark.parametrize("model_name", ["nano-banana-2.1", "nano-banana-3"])
def test_image_tools_expose_public_models_without_official_variant(model_name):
    tools = {tool.name: tool for tool in mcp._tool_manager.list_tools()}
    for name in ("nanobanana_generate_image", "nanobanana_edit_image"):
        model = tools[name].parameters["properties"]["model"]
        assert model_name in model["enum"]
        assert f"{model_name}:official" not in model["enum"]
        assert model["default"] == "nano-banana"


@pytest.mark.asyncio
@pytest.mark.parametrize("model_name", ["nano-banana-2.1", "nano-banana-3"])
@pytest.mark.parametrize("resolution", ["1K", "2K", "4K"])
@pytest.mark.parametrize(
    ("tool_name", "action", "extra_arguments"),
    [
        ("nanobanana_generate_image", "generate", {}),
        (
            "nanobanana_edit_image",
            "edit",
            {"image_urls": ["https://example.com/image.png"]},
        ),
    ],
)
async def test_dispatch_forwards_public_models(
    monkeypatch, model_name, resolution, tool_name, action, extra_arguments
):
    captured_payload: dict[str, object] = {}

    async def mock_request(endpoint, payload):
        captured_payload.update(payload)
        assert endpoint == "/nano-banana/images"
        return {"task_id": "test-task-123"}

    monkeypatch.setattr(image_tools.client, "request", mock_request)
    result = await mcp.call_tool(
        tool_name,
        {
            "prompt": "test",
            "model": model_name,
            "resolution": resolution,
            "count": 2,
            **extra_arguments,
        },
    )

    assert result
    assert captured_payload["action"] == action
    assert captured_payload["model"] == model_name
    assert captured_payload["resolution"] == resolution
    assert captured_payload["count"] == 2
    assert captured_payload["async"] is True
    if action == "edit":
        assert captured_payload["image_urls"] == extra_arguments["image_urls"]
        assert "aspect_ratio" not in captured_payload


@pytest.mark.asyncio
@pytest.mark.parametrize("model_name", ["nano-banana-2.1", "nano-banana-3"])
@pytest.mark.parametrize("tool_name", ["nanobanana_generate_image", "nanobanana_edit_image"])
async def test_dispatch_rejects_unsupported_official_models(monkeypatch, model_name, tool_name):
    async def unexpected_request(*_args, **_kwargs):
        pytest.fail("An unsupported model must not reach the API")

    monkeypatch.setattr(image_tools.client, "request", unexpected_request)
    arguments = {"prompt": "test", "model": f"{model_name}:official"}
    if tool_name == "nanobanana_edit_image":
        arguments["image_urls"] = ["https://example.com/image.png"]
    with pytest.raises(ToolError):
        await mcp.call_tool(tool_name, arguments)


@pytest.mark.asyncio
async def test_edit_image_forwards_count_and_callback(monkeypatch, mock_image_response):
    captured_payload: dict[str, object] = {}

    async def mock_edit_image_async(**kwargs):
        captured_payload.update(kwargs)
        return mock_image_response

    monkeypatch.setattr(image_tools.client, "edit_image_async", mock_edit_image_async)

    response = await image_tools.nanobanana_edit_image(
        prompt="test",
        image_urls=["https://example.com/image.png"],
        count=2,
        callback_url="https://example.com/callback",
    )

    assert captured_payload["count"] == 2
    assert captured_payload["callback_url"] == "https://example.com/callback"
    assert json.loads(response)["task_id"] == "test-task-123"
    assert "background" not in captured_payload
    assert "layers" not in captured_payload


@pytest.mark.asyncio
@pytest.mark.parametrize("tool_name", ["nanobanana_generate_image", "nanobanana_edit_image"])
@pytest.mark.parametrize(
    "options",
    [
        {"resolution": "8K", "count": 2},
        {"background": "transparent"},
        {"background": "auto", "layers": False},
        {"background": "opaque", "layers": True, "count": 1},
        {"background": "auto", "layers": True},
        {"layers": True},
    ],
)
async def test_dispatch_forwards_nano_banana_3_image_options(monkeypatch, tool_name, options):
    captured_payload = {}

    async def mock_request(endpoint, payload):
        assert endpoint == "/nano-banana/images"
        captured_payload.update(payload)
        return {"task_id": "test-task-123"}

    monkeypatch.setattr(image_tools.client, "request", mock_request)
    arguments = {"prompt": "A ceramic vase", "model": "nano-banana-3", **options}
    if tool_name == "nanobanana_edit_image":
        arguments["image_urls"] = ["https://example.com/image.png"]
    await mcp.call_tool(tool_name, arguments)
    assert captured_payload == {
        **arguments,
        "action": "edit" if tool_name == "nanobanana_edit_image" else "generate",
        "async": True,
        **({"aspect_ratio": "1:1"} if tool_name == "nanobanana_generate_image" else {}),
    }


@pytest.mark.asyncio
@pytest.mark.parametrize("tool_name", ["nanobanana_generate_image", "nanobanana_edit_image"])
@pytest.mark.parametrize(
    "options",
    [
        {"model": "nano-banana-2.1", "resolution": "8K"},
        {"model": "nano-banana-pro", "background": "transparent"},
        {"model": "nano-banana", "layers": True},
        {"layers": True, "count": 2},
        {"layers": True, "background": "transparent"},
        {"background": "invalid"},
        {"resolution": "16K"},
    ],
)
async def test_dispatch_rejects_invalid_image_options_before_http(monkeypatch, tool_name, options):
    async def unexpected_request(*_args, **_kwargs):
        pytest.fail("Invalid image options must not reach the API")

    monkeypatch.setattr(image_tools.client, "request", unexpected_request)
    arguments = {"prompt": "test", "model": "nano-banana-3", **options}
    if tool_name == "nanobanana_edit_image":
        arguments["image_urls"] = ["https://example.com/image.png"]
    with pytest.raises(ToolError):
        await mcp.call_tool(tool_name, arguments)


def test_image_option_schemas_and_lobehub_projection_match():
    from pathlib import Path

    manifest = json.loads((Path(__file__).parents[1] / "lobehub/lhm.plugin.json").read_text())
    declarations = {tool["name"]: tool["inputSchema"] for tool in manifest["tools"]}
    tools = {tool.name: tool for tool in mcp._tool_manager.list_tools()}
    for name in ("nanobanana_generate_image", "nanobanana_edit_image"):
        schema = tools[name].parameters
        for option in ("resolution", "background", "layers", "model"):
            assert schema["properties"][option] == declarations[name]["properties"][option]
        assert schema["properties"]["resolution"]["anyOf"][0]["enum"] == ["1K", "2K", "4K", "8K"]
        assert schema["properties"]["background"]["anyOf"][0]["enum"] == [
            "auto",
            "opaque",
            "transparent",
        ]
        assert "background" not in schema["required"]
        assert "layers" not in schema["required"]
