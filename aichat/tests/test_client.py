"""Unit tests for HTTP client."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from core.client import AiChatClient
from core.exceptions import AiChatAPIError, AiChatAuthError, AiChatTimeoutError
from tools import chat_tools


@pytest.fixture
def client():
    """Create a client instance for testing."""
    return AiChatClient(api_token="test-token", base_url="https://api.test.com")


class TestAiChatClient:
    """Tests for AiChatClient class."""

    def test_init_with_params(self):
        """Test client initialization with explicit parameters."""
        client = AiChatClient(api_token="my-token", base_url="https://custom.api.com")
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
        client = AiChatClient(api_token="", base_url="https://api.test.com")
        with pytest.raises(AiChatAuthError, match="not configured"):
            client._get_headers()

    @pytest.mark.asyncio
    async def test_create_conversation_success(self, client, mock_conversation_response):
        """Test successful conversation creation."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_conversation_response

        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_http_client.return_value.__aenter__.return_value = mock_instance

            result = await client.create_conversation(
                question="What is the capital of France?",
                model="gpt-4.1",
            )
            assert result == mock_conversation_response
            assert result["answer"] == "I am a highly intelligent question answering AI."

    @pytest.mark.asyncio
    async def test_create_conversation_with_id(self, client, mock_conversation_response):
        """Test conversation creation with existing conversation ID."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_conversation_response

        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_http_client.return_value.__aenter__.return_value = mock_instance

            result = await client.create_conversation(
                question="Tell me more.",
                model="gpt-4.1",
                conversation_id="64a67fff-61dc-4801-8339-2c69334c61d6",
            )
            assert result == mock_conversation_response

            # Verify the payload included the conversation ID
            call_args = mock_instance.post.call_args
            payload = call_args[1]["json"]
            assert payload["id"] == "64a67fff-61dc-4801-8339-2c69334c61d6"

    @pytest.mark.asyncio
    async def test_create_conversation_auth_error_401(self, client):
        """Test 401 response raises auth error."""
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.json.return_value = {
            "error": {"code": "invalid_token", "message": "Invalid API token"}
        }
        mock_response.headers = {"content-type": "application/json"}
        mock_response.text = "Invalid API token"

        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_http_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(AiChatAuthError, match="Invalid API token"):
                await client.create_conversation(question="Hello", model="gpt-4.1")

    @pytest.mark.asyncio
    async def test_create_conversation_timeout(self, client):
        """Test timeout raises timeout error."""
        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.side_effect = httpx.TimeoutException("Timeout")
            mock_http_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(AiChatTimeoutError, match="timed out"):
                await client.create_conversation(question="Hello", model="gpt-4.1")

    @pytest.mark.asyncio
    async def test_create_conversation_http_error(self, client):
        """Test HTTP error raises API error."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.json.return_value = {
            "error": {"code": "api_error", "message": "Internal Server Error"}
        }
        mock_response.headers = {"content-type": "application/json"}
        mock_response.text = "Internal Server Error"

        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_http_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(AiChatAPIError, match="Internal Server Error") as exc_info:
                await client.create_conversation(question="Hello", model="gpt-4.1")

            assert exc_info.value.status_code == 500

    @pytest.mark.asyncio
    async def test_create_conversation_payload_structure(self, client, mock_conversation_response):
        """Test that the payload is correctly structured."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_conversation_response

        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_http_client.return_value.__aenter__.return_value = mock_instance

            await client.create_conversation(
                question="What is AI?",
                model="gpt-4o",
                stateful=True,
                references=["https://example.com"],
            )

            call_args = mock_instance.post.call_args
            payload = call_args[1]["json"]
            assert payload["question"] == "What is AI?"
            assert payload["model"] == "gpt-4o"
            assert payload["stateful"] is True
            assert payload["references"] == ["https://example.com"]
            assert "id" not in payload
            assert "preset" not in payload

    @pytest.mark.asyncio
    async def test_create_conversation_v2_success(self, client, mock_conversation_response):
        """Test successful aichat2 conversation request."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_conversation_response

        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_http_client.return_value.__aenter__.return_value = mock_instance

            result = await client.create_conversation_v2(
                model="gpt-4.1",
                action="chat",
                question="Hello",
                offset=0,
                limit=100,
            )
            assert result == mock_conversation_response

            call_args = mock_instance.post.call_args
            assert call_args[1]["json"]["model"] == "gpt-4.1"
            assert call_args[1]["json"]["action"] == "chat"
            assert call_args[1]["json"]["question"] == "Hello"

    @pytest.mark.asyncio
    @pytest.mark.parametrize("model", ["kimi-k3.1-pro", "kimi-k3"])
    async def test_create_conversation_v2_preserves_kimi_alias(
        self, client, mock_conversation_response, model
    ):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_conversation_response
        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.return_value = mock_response
            mock_http_client.return_value.__aenter__.return_value = mock_instance
            await client.create_conversation_v2(model=model, question="hello")
        mock_instance.post.assert_awaited_once_with(
            "https://api.test.com/aichat2/conversations",
            json={"model": model, "question": "hello"},
            headers=client._get_headers(),
            timeout=client.timeout,
        )

    @pytest.mark.asyncio
    async def test_create_conversation_v2_timeout(self, client):
        """Test aichat2 timeout handling."""
        with patch("httpx.AsyncClient") as mock_http_client:
            mock_instance = AsyncMock()
            mock_instance.post.side_effect = httpx.TimeoutException("Timeout")
            mock_http_client.return_value.__aenter__.return_value = mock_instance

            with pytest.raises(AiChatTimeoutError, match="/aichat2/conversations"):
                await client.create_conversation_v2(model="gpt-4.1")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("arguments", "expected_payload", "response"),
    [
        (
            {"action": "retrieve", "conversation_id": "saved-id"},
            {"action": "retrieve", "id": "saved-id"},
            {"id": "saved-id", "messages": []},
        ),
        (
            {"action": "retrieve_batch", "ids": ["saved-id"]},
            {"action": "retrieve_batch", "ids": ["saved-id"]},
            {"items": [], "count": 0},
        ),
        (
            {"action": "retrieve_batch", "user_id": "user-id"},
            {"action": "retrieve_batch", "user_id": "user-id"},
            {"items": [], "count": 0},
        ),
        (
            {"action": "retrieve_batch", "application_id": "app-id"},
            {"action": "retrieve_batch", "application_id": "app-id"},
            {"items": [], "count": 0},
        ),
        (
            {"action": "update", "conversation_id": "saved-id", "title": "", "messages": []},
            {"action": "update", "id": "saved-id", "title": "", "messages": []},
            {"id": "saved-id", "title": "", "messages": []},
        ),
        (
            {"action": "delete", "conversation_id": "saved-id"},
            {"action": "delete", "id": "saved-id"},
            {"id": "saved-id", "deleted": True},
        ),
    ],
)
async def test_v1_management_dispatch_preserves_wire_contract(
    client, monkeypatch, respx_mock, arguments, expected_payload, response
):
    monkeypatch.setattr(chat_tools, "client", client)
    route = respx_mock.post("https://api.test.com/aichat/conversations").respond(200, json=response)
    content, _ = await chat_tools.mcp.call_tool("aichat_create_conversation", arguments)
    assert json.loads(content[0].text) == response
    assert route.call_count == 1
    request = route.calls.last.request
    assert json.loads(request.content) == expected_payload
    assert request.headers["authorization"] == "Bearer test-token"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("action", "fields", "response"),
    [
        ("retrieve", {"id": "saved-id"}, {"id": "saved-id", "messages": []}),
        ("retrieve_batch", {}, {"items": [], "total": 0}),
        (
            "update",
            {"id": "saved-id", "title": "", "messages": []},
            {"id": "saved-id", "success": True},
        ),
        ("delete", {"id": "saved-id"}, {"id": "saved-id", "success": True}),
        (
            "share",
            {"id": "saved-id"},
            {"id": "saved-id", "share_id": "snapshot-id", "shared_at": "2026-11-30T00:00:00Z"},
        ),
        ("unshare", {"id": "saved-id"}, {"id": "saved-id", "success": True}),
    ],
)
async def test_v2_management_dispatch_preserves_wire_contract(
    client, monkeypatch, respx_mock, action, fields, response
):
    monkeypatch.setattr(chat_tools, "client", client)
    route = respx_mock.post("https://api.test.com/aichat2/conversations").respond(
        200, json=response
    )
    content, _ = await chat_tools.mcp.call_tool(
        "aichat_create_conversation_v2", {"action": action, **fields}
    )
    assert json.loads(content[0].text) == response
    assert route.call_count == 1
    payload = json.loads(route.calls.last.request.content)
    assert payload["action"] == action
    assert "model" not in payload
    assert "question" not in payload
    for name, value in fields.items():
        assert payload[name] == value
