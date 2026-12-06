import asyncio
import json
from pathlib import Path
from typing import get_args

import httpx
import pytest
from mcp.server.fastmcp.exceptions import ToolError

from core.config import settings
from core.models import ChatModel, CountTokensModel, MessagesModel
from core.server import mcp
from scripts.sync_models import render
from tools import claude_tools  # noqa: F401


def run(name, arguments):
    result = asyncio.run(mcp.call_tool(name, arguments))
    return json.loads(result[0][0].text if isinstance(result, tuple) else result[0].text)


def test_model_projection_matches_each_operation():
    spec = json.loads((Path(__file__).parent / "fixture-claude-contract.json").read_text())
    assert (Path(__file__).parents[1] / "core/models.py").read_text() == render(spec)
    assert "claude-fable-5-2" in get_args(MessagesModel)
    assert "claude-fable-5-2" not in get_args(CountTokensModel)
    assert "claude-fable-5-2" in get_args(ChatModel)
    assert "claude-sonnet-5-5" in get_args(ChatModel)
    assert "claude-sonnet-5-5" in get_args(MessagesModel)
    assert "claude-sonnet-5-5" in get_args(CountTokensModel)


@pytest.mark.parametrize(
    "name,arguments,path,extra,response",
    [
        (
            "claude_create_message",
            {
                "model": "claude-opus-5-5",
                "messages": [{"role": "user", "content": "Hi"}],
                "max_tokens": 30,
                "thinking": {"type": "disabled"},
            },
            "/v1/messages",
            {"max_tokens": 30, "thinking": {"type": "disabled"}, "stream": False},
            {
                "content": [{"type": "text", "text": "Hi"}],
                "usage": {"input_tokens": 4, "output_tokens": 1},
            },
        ),
        (
            "claude_count_tokens",
            {"model": "claude-opus-5-5", "messages": [{"role": "user", "content": "Hi"}]},
            "/v1/messages/count_tokens",
            {},
            {"input_tokens": 4},
        ),
        (
            "claude_chat_completion",
            {
                "model": "claude-fable-5-2",
                "messages": [{"role": "user", "content": "Hi"}],
                "reasoning_effort": "high",
            },
            "/v1/chat/completions",
            {"reasoning_effort": "high", "stream": False},
            {
                "choices": [{"message": {"role": "assistant", "content": "Hi"}}],
                "usage": {"total_tokens": 5},
            },
        ),
        (
            "claude_chat_completion",
            {
                "model": "claude-sonnet-5-5",
                "messages": [{"role": "user", "content": "Hi"}],
            },
            "/v1/chat/completions",
            {"stream": False},
            {"choices": [{"message": {"role": "assistant", "content": "Hi"}}]},
        ),
    ],
)
def test_operations_forward_once_and_preserve_response(
    monkeypatch, name, arguments, path, extra, response
):
    calls = []

    async def send(_self, url, *, json, headers):
        calls.append((url, json, headers))
        return httpx.Response(200, json=response)

    monkeypatch.setattr(httpx.AsyncClient, "post", send)
    assert run(name, arguments) == response
    assert len(calls) == 1 and calls[0][0] == "https://claude.test" + path
    assert calls[0][1] == {**arguments, **extra}
    assert calls[0][2]["authorization"] == "Bearer fixture-key"
    assert ("anthropic-version" in calls[0][2]) is path.startswith("/v1/messages")


@pytest.mark.parametrize("status", [301, 400, 403, 429, 500])
def test_failure_never_retries_or_exposes_response(monkeypatch, status):
    calls = []

    async def send(_self, url, *, json, headers):  # noqa: ARG001
        calls.append(url)
        return httpx.Response(status, json={"error": {"message": "private detail"}})

    monkeypatch.setattr(httpx.AsyncClient, "post", send)
    with pytest.raises(ToolError) as error:
        run(
            "claude_create_message",
            {
                "model": "claude-opus-5-5",
                "messages": [{"role": "user", "content": "Hi"}],
                "max_tokens": 30,
            },
        )
    assert str(status) in str(error.value) and "private detail" not in str(error.value)
    assert len(calls) == 1


@pytest.mark.parametrize("token", ["", "Bearer fixture-key"])
def test_invalid_key_never_reaches_network(monkeypatch, token):
    monkeypatch.setattr(settings, "api_token", token)

    async def send(*_args, **_kwargs):
        pytest.fail("invalid key reached the network")

    monkeypatch.setattr(httpx.AsyncClient, "post", send)
    with pytest.raises(ToolError, match="raw Ace Data Cloud application key"):
        run(
            "claude_count_tokens",
            {"model": "claude-opus-5-5", "messages": [{"role": "user", "content": "Hi"}]},
        )


@pytest.mark.parametrize("response", [[], {"success": False}, {"error": {"message": "private"}}])
def test_unexpected_success_response_is_not_reported_as_success(monkeypatch, response):
    calls = []

    async def send(_self, url, *, json, headers):  # noqa: ARG001
        calls.append(url)
        return httpx.Response(200, json=response)

    monkeypatch.setattr(httpx.AsyncClient, "post", send)
    with pytest.raises(ToolError) as error:
        run(
            "claude_count_tokens",
            {"model": "claude-opus-5-5", "messages": [{"role": "user", "content": "Hi"}]},
        )
    assert "private" not in str(error.value)
    assert len(calls) == 1


def test_connection_error_does_not_retry(monkeypatch):
    calls = []

    async def send(_self, url, *, json, headers):  # noqa: ARG001
        calls.append(url)
        raise httpx.ConnectError("private detail")

    monkeypatch.setattr(httpx.AsyncClient, "post", send)
    with pytest.raises(ToolError) as error:
        run(
            "claude_create_message",
            {
                "model": "claude-opus-5-5",
                "messages": [{"role": "user", "content": "Hi"}],
                "max_tokens": 30,
            },
        )
    assert "private detail" not in str(error.value)
    assert len(calls) == 1


@pytest.mark.parametrize(
    "name,arguments",
    [
        (
            "claude_count_tokens",
            {"model": "claude-fable-5-2", "messages": [{"role": "user", "content": "Hi"}]},
        ),
        ("claude_create_message", {"model": "claude-opus-5-5", "messages": [], "max_tokens": 30}),
        (
            "claude_create_message",
            {
                "model": "claude-opus-5-5",
                "messages": [{"role": "user", "content": "Hi"}],
                "max_tokens": 30,
                "temperature": 1.1,
            },
        ),
        (
            "claude_create_message",
            {
                "model": "claude-opus-5-5",
                "messages": [{"role": "user", "content": "Hi"}],
                "max_tokens": 0,
            },
        ),
        (
            "claude_chat_completion",
            {
                "model": "claude-opus-5-5",
                "messages": [{"role": "user", "content": "Hi"}],
                "reasoning_effort": "unknown",
            },
        ),
    ],
)
def test_invalid_inputs_do_not_send(monkeypatch, name, arguments):
    async def send(*_args, **_kwargs):
        pytest.fail("invalid input reached the network")

    monkeypatch.setattr(httpx.AsyncClient, "post", send)
    with pytest.raises(ToolError):
        run(name, arguments)
