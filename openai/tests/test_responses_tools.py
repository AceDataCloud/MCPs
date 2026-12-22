"""Unit tests for Responses API tools."""

import json

import pytest

from tools import responses_tools


@pytest.mark.asyncio
async def test_openai_create_response_forwards_spec_params(monkeypatch):
    captured_payload: dict[str, object] = {}

    async def mock_responses(**kwargs):
        captured_payload.update(kwargs)
        return {"id": "resp-1"}

    monkeypatch.setattr(responses_tools.client, "responses", mock_responses)

    response = await responses_tools.openai_create_response(
        input=[{"role": "user", "content": "hello"}],
        response_format={"type": "json_object"},
        stream=False,
        tools=[{"type": "web_search_preview"}],
        tool_choice="auto",
        parallel_tool_calls=True,
        include=["output_text"],
        reasoning={"effort": "medium"},
        text={"format": {"type": "text"}},
        max_output_tokens=256,
        store=False,
        stream_options={"include_usage": True},
    )

    assert captured_payload["response_format"] == {"type": "json_object"}
    assert captured_payload["stream"] is False
    assert captured_payload["tools"] == [{"type": "web_search_preview"}]
    assert captured_payload["tool_choice"] == "auto"
    assert captured_payload["parallel_tool_calls"] is True
    assert captured_payload["include"] == ["output_text"]
    assert captured_payload["reasoning"] == {"effort": "medium"}
    assert captured_payload["text"] == {"format": {"type": "text"}}
    assert captured_payload["max_output_tokens"] == 256
    assert captured_payload["store"] is False
    assert captured_payload["stream_options"] == {"include_usage": True}
    assert "background" not in captured_payload
    assert json.loads(response) == {"id": "resp-1"}


@pytest.mark.asyncio
async def test_responses_schema_omits_background():
    from core.server import mcp

    tools = await mcp.list_tools()
    tool = next(tool for tool in tools if tool.name == "openai_create_response")
    assert "background" not in tool.inputSchema["properties"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "model",
    ["gemini-4-argon", "gemini-4-carbon", "gemini-4-hydrogen", "gemini-4-neon", "gemini-3.8-flash"],
)
@pytest.mark.parametrize("store", [None, False])
async def test_gemini_responses_dispatch_preserves_history_and_storage(monkeypatch, model, store):
    from pathlib import Path
    from unittest.mock import AsyncMock

    from core.server import mcp

    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"},
        {"role": "user", "content": [{"type": "input_text", "text": "Continue"}]},
    ]
    request = AsyncMock(return_value={"id": "resp-test"})
    monkeypatch.setattr(responses_tools.client, "responses", request)
    arguments = {
        "model": model,
        "input": history,
        "tools": [{"type": "function", "name": "lookup", "parameters": {"type": "object"}}],
    }
    if store is not None:
        arguments["store"] = store
    content, _ = await mcp.call_tool("openai_create_response", arguments)
    assert json.loads(content[0].text) == {"id": "resp-test"}
    request.assert_awaited_once_with(**arguments)
    manifest = json.loads((Path(__file__).parents[1] / "lobehub/lhm.plugin.json").read_text())
    tool = next(t for t in manifest["tools"] if t["name"] == "openai_create_response")
    assert model in tool["inputSchema"]["properties"]["model"]["enum"]
    chat_schema = mcp._tool_manager._tools["openai_chat_completion"].parameters
    assert model not in chat_schema["properties"]["model"]["enum"]


@pytest.mark.asyncio
async def test_openai_create_response_accepts_string_input(monkeypatch):
    captured_payload: dict[str, object] = {}

    async def mock_responses(**kwargs):
        captured_payload.update(kwargs)
        return {"id": "resp-2"}

    monkeypatch.setattr(responses_tools.client, "responses", mock_responses)

    await responses_tools.openai_create_response(input="hello")

    assert captured_payload["input"] == "hello"
