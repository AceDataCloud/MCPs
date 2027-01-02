"""Tests for the structured MCP telemetry boundary."""

import json
import logging

import pytest
from mcp.server.fastmcp.exceptions import ToolError

from core.telemetry import (
    TelemetryContext,
    TelemetryFastMCP,
    _current_context,
    instrument_oauth_provider,
)


def _events(caplog: pytest.LogCaptureFixture) -> list[dict[str, object]]:
    return [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "mcp.telemetry"
    ]


@pytest.mark.asyncio
async def test_tool_call_emits_safe_success_event(caplog: pytest.LogCaptureFixture):
    server = TelemetryFastMCP("test-server", host="127.0.0.1")

    @server.tool()
    async def hello(name: str) -> str:
        return f"hello {name}"

    with caplog.at_level(logging.INFO, logger="mcp.telemetry"):
        result = await server.call_tool("hello", {"name": "Ada"})

    assert result
    events = _events(caplog)
    assert len(events) == 1
    assert events[0]["event"] == "mcp_tool_call"
    assert events[0]["server_slug"] == "test-server"
    assert events[0]["tool_name"] == "hello"
    assert events[0]["outcome"] == "success"
    assert "arguments" not in events[0]
    assert "result" not in events[0]


@pytest.mark.asyncio
async def test_tool_call_emits_error_without_exception_message(
    caplog: pytest.LogCaptureFixture,
):
    server = TelemetryFastMCP("test-server", host="127.0.0.1")

    @server.tool()
    async def fail() -> str:
        raise RuntimeError("contains user data")

    with caplog.at_level(logging.INFO, logger="mcp.telemetry"), pytest.raises(ToolError):
        await server.call_tool("fail", {})

    events = _events(caplog)
    assert len(events) == 1
    assert events[0]["outcome"] == "error"
    assert events[0]["error_type"]
    assert "contains user data" not in caplog.text


def test_context_correlation_headers_are_available():
    context_token = _current_context.set(
        TelemetryContext(
            request_id="req-1",
            client_id="client-1",
            server_slug="acedatacloud",
            tool_name="list_docs",
            credential_fingerprint="fingerprint",
            transport="http",
            auth_mode="oauth",
        )
    )
    try:
        from core.client import PlatformClient

        headers = PlatformClient(api_token="token", base_url="https://example.com")._get_headers()
    finally:
        _current_context.reset(context_token)

    assert headers["x-request-id"] == "req-1"
    assert headers["x-mcp-entrypoint"] == "mcp"
    assert headers["x-mcp-server"] == "acedatacloud"
    assert headers["x-mcp-tool"] == "list_docs"
    assert headers["x-mcp-client"] == "client-1"


def test_request_api_token_context_can_be_cleared():
    from core.client import clear_request_api_token, get_request_api_token, set_request_api_token

    token_state = set_request_api_token("stale-token")
    try:
        clear_request_api_token()
        assert get_request_api_token() is None
    finally:
        from core.client import reset_request_api_token

        reset_request_api_token(token_state)


@pytest.mark.asyncio
async def test_oauth_wrapper_records_status_without_secret(caplog: pytest.LogCaptureFixture):
    class Provider:
        async def load_access_token(self, token: str):
            assert token == "secret-token"
            return None

    provider = instrument_oauth_provider(Provider())
    with caplog.at_level(logging.INFO, logger="mcp.telemetry"):
        result = await provider.load_access_token("secret-token")

    assert result is None
    events = _events(caplog)
    assert len(events) == 1
    assert events[0]["event"] == "mcp_oauth"
    assert events[0]["phase"] == "access_validate"
    assert events[0]["outcome"] == "error"
    assert "secret-token" not in caplog.text
