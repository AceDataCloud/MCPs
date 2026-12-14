"""Unit tests for HTTP client."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
import respx
from mcp.server.fastmcp.exceptions import ToolError

from core.client import MinimaxClient
from core.exceptions import MinimaxAPIError, MinimaxAuthError, MinimaxTimeoutError


@pytest.fixture
def client():
    """Create a client instance for testing."""
    return MinimaxClient(api_token="test-token", base_url="https://api.test.com")


class TestMinimaxClient:
    """Tests for MinimaxClient class."""

    def test_init_with_params(self):
        """Test client initialization with explicit parameters."""
        client = MinimaxClient(api_token="my-token", base_url="https://custom.api.com")
        assert client.api_token == "my-token"
        assert client.base_url == "https://custom.api.com"

    def test_get_headers(self, client):
        """Test that headers are correctly generated."""
        headers = client._get_headers()
        assert headers["accept"] == "application/json"
        assert headers["authorization"] == "Bearer test-token"
        assert headers["content-type"] == "application/json"

    def test_get_headers_no_token(self):
        """Test that missing token raises auth error."""
        client = MinimaxClient(api_token="", base_url="https://api.test.com")
        with pytest.raises(MinimaxAuthError, match="not configured"):
            client._get_headers()

    @pytest.mark.asyncio
    async def test_request_success(self, client, mock_video_response):
        """Test successful API request."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_video_response

        with patch("httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_client.return_value.__aenter__.return_value = mock_instance

            result = await client.request(
                "/minimax/videos",
                {"model": "MiniMax-H3", "content": [{"type": "text", "text": "fox"}]},
            )
            assert result == mock_video_response

    @pytest.mark.asyncio
    async def test_request_auth_error_401(self, client):
        """Test 401 response raises auth error."""
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.json.return_value = {
            "error": {"code": "unauthorized", "message": "Invalid API token"}
        }
        mock_response.headers = {"content-type": "application/json"}
        mock_response.text = "Invalid API token"

        with patch("httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(MinimaxAuthError, match="Invalid API token"):
                await client.request("/minimax/videos", {})

    @pytest.mark.asyncio
    async def test_request_timeout(self, client):
        """Test timeout raises timeout error."""
        with patch("httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.post.side_effect = httpx.TimeoutException("Timeout")
            mock_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(MinimaxTimeoutError, match="timed out"):
                await client.request("/minimax/videos", {})

    @pytest.mark.asyncio
    async def test_request_http_error(self, client):
        """Test HTTP error raises API error."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.json.return_value = {
            "error": {"code": "internal_error", "message": "Internal Server Error"}
        }
        mock_response.headers = {"content-type": "application/json"}
        mock_response.text = "Internal Server Error"

        with patch("httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(MinimaxAPIError, match="Internal Server Error") as exc_info:
                await client.request("/minimax/videos", {})

            assert exc_info.value.status_code == 500

    @pytest.mark.asyncio
    async def test_request_worker_error_uses_documented_type(self, client):
        """Test documented WorkerError responses expose the worker error type."""
        mock_response = MagicMock()
        mock_response.status_code = 422
        mock_response.json.return_value = {
            "type": "error",
            "error": {
                "type": "unprocessable_entity_error",
                "message": "The request did not pass content safety checks.",
                "http_code": "422",
            },
            "request_id": "req_123",
        }
        mock_response.text = "worker error"

        with patch("httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(MinimaxAPIError, match="content safety") as exc_info:
                await client.request("/minimax/videos", {})

            assert exc_info.value.code == "unprocessable_entity_error"
            assert exc_info.value.status_code == 422

    @pytest.mark.asyncio
    async def test_request_invalid_json_error_uses_documented_code(self, client):
        """Test documented InvalidJsonError responses expose the top-level code."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.json.return_value = {
            "code": "bad_request",
            "detail": "The request body must be a JSON object.",
        }
        mock_response.text = "bad request"

        with patch("httpx.AsyncClient") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(MinimaxAPIError, match="JSON object") as exc_info:
                await client.request("/minimax/tasks", {})

            assert exc_info.value.code == "bad_request"
            assert exc_info.value.status_code == 400


@pytest.mark.asyncio
async def test_m4_tool_preserves_conversation_response_and_usage(monkeypatch):
    from core.server import mcp
    from tools import chat_tools, info_tools

    monkeypatch.setattr(chat_tools.client, "api_token", "test-token")
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Describe the clip"},
                {"type": "video_url", "video_url": {"url": "https://example.com/clip.mp4"}},
                {"type": "image_url", "image_url": {"url": "https://example.com/frame.png"}},
            ],
        },
        {
            "role": "assistant",
            "content": None,
            "reasoning_content": "reasoning fixture",
            "tool_calls": [
                {
                    "id": "call-fixture",
                    "type": "function",
                    "function": {"name": "lookup", "arguments": "{}"},
                }
            ],
        },
        {"role": "tool", "tool_call_id": "call-fixture", "content": "lookup result"},
    ]
    arguments = {
        "model": "MiniMax-M4",
        "messages": messages,
        "max_completion_tokens": 256,
        "reasoning_effort": "low",
        "tools": [{"type": "function", "function": {"name": "lookup"}}],
    }
    answer = {
        "id": "chat-fixture",
        "model": "MiniMax-M4",
        "choices": [{"message": {"role": "assistant", "content": "A clip."}}],
        "usage": {
            "prompt_tokens": 120,
            "prompt_tokens_details": {"cached_tokens": 20},
            "completion_tokens": 30,
        },
    }
    with respx.mock() as upstream:
        route = upstream.post("https://api.acedata.cloud/minimax/chat/completions").respond(
            200, json=answer
        )
        content, _ = await mcp.call_tool("minimax_chat_completion", arguments)
    assert json.loads(content[0].text) == answer
    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == {**arguments, "stream": False}
    assert route.calls.last.request.headers["authorization"] == "Bearer test-token"
    assert "MiniMax-M4" in await info_tools.minimax_list_models()
    assert "minimax_chat_completion" in await info_tools.minimax_list_actions()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "arguments",
    [
        {"messages": []},
        {"messages": [{"role": "user", "content": "hello"}], "model": "MiniMax-H3"},
        {"messages": [{"role": "user", "content": "hello"}], "max_completion_tokens": 0},
        {"messages": [{"role": "user", "content": "hello"}], "max_tokens": 262145},
        {"messages": [{"role": "user", "content": "hello"}], "reasoning_effort": "none"},
        {"messages": [{"role": "user", "content": "hello"}], "stream": True},
    ],
)
async def test_m4_invalid_arguments_never_send_a_request(monkeypatch, arguments):
    from core.server import mcp
    from tools import chat_tools

    request = AsyncMock()
    monkeypatch.setattr(chat_tools.client, "chat_completions", request)
    with pytest.raises(ToolError):
        await mcp.call_tool("minimax_chat_completion", arguments)
    request.assert_not_awaited()


@pytest.mark.asyncio
async def test_m4_max_tokens_alias_and_default_model(monkeypatch):
    from tools import chat_tools

    request = AsyncMock(return_value={"choices": []})
    monkeypatch.setattr(chat_tools.client, "chat_completions", request)
    await chat_tools.minimax_chat_completion(
        messages=[{"role": "user", "content": "hello"}], max_tokens=64
    )
    assert request.await_args.kwargs == {
        "model": "MiniMax-M4",
        "messages": [{"role": "user", "content": "hello"}],
        "max_tokens": 64,
        "stream": False,
    }


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [401, 403, 429, 503])
async def test_m4_http_errors_are_not_retried(monkeypatch, status):
    from core.server import mcp
    from tools import chat_tools

    monkeypatch.setattr(chat_tools.client, "api_token", "test-token")
    with respx.mock() as upstream:
        route = upstream.post("https://api.acedata.cloud/minimax/chat/completions").respond(
            status, json={"error": {"code": "fixture_error", "message": "Request rejected"}}
        )
        with pytest.raises(ToolError, match="Request rejected"):
            await mcp.call_tool(
                "minimax_chat_completion", {"messages": [{"role": "user", "content": "hello"}]}
            )
    assert route.call_count == 1
