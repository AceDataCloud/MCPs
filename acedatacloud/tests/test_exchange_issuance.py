"""A management MCP may redirect a user to the console before issuing any secret."""

import json
from unittest.mock import AsyncMock

import pytest

from contracts.management_surface import SURFACE_TOOLS
from core.client import client
from tools.management_tools import build_tool
from tools.user.credentials import acedatacloud_create_credential, acedatacloud_rotate_credential
from tools.write_tools import acedatacloud_create_platform_token


@pytest.mark.asyncio
async def test_console_handoff_never_discards_the_only_copy(monkeypatch):
    monkeypatch.setenv("MCP_TOKEN_EXCHANGE_ENABLED", "true")
    post = AsyncMock()
    payload = AsyncMock()
    monkeypatch.setattr(client, "post", post)
    monkeypatch.setattr(client, "request_payload", payload)
    tools = [
        acedatacloud_create_credential("application", confirm=True),
        acedatacloud_rotate_credential("credential", confirm=True),
        acedatacloud_create_platform_token(confirm=True),
    ]
    for spec in SURFACE_TOOLS:
        if "/token" in spec.get("disclose", []):
            tools.append(build_tool(spec)(application_id="application", confirm=True))
    assert len(tools) == 5
    for tool in tools:
        result = json.loads(await tool)
        assert result["status"] == "console_required"
        assert result["url"].startswith("https://platform.acedata.cloud/console/")
    post.assert_not_called()
    payload.assert_not_called()
