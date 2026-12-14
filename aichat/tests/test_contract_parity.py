"""Public model aliases and generated discovery must agree."""

from typing import get_args
from unittest.mock import AsyncMock

import pytest

from core.server import mcp
from core.types import AiChatModel, AiChatV2Model
from tools import chat_tools, info_tools


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "model",
    [
        "gpt-6.3-astra",
        "gemini-3.8-flash",
        "glm-4.5",
        "glm-4.5v",
        "glm-5.4",
        "glm-5.3-flash",
        "glm-5.3-flashx",
        "o3-all",
        "o4-mini-all",
    ],
)
async def test_published_model_v1_dispatch(monkeypatch, model):
    request = AsyncMock(return_value={"answer": "hello"})
    monkeypatch.setattr(chat_tools.client, "create_conversation", request)
    await mcp.call_tool("aichat_create_conversation", {"question": "hello", "model": model})
    assert request.await_args.kwargs["model"] == model


@pytest.mark.asyncio
async def test_discovery_matches_both_endpoint_enums():
    listing = await info_tools.aichat_list_models()
    v1, rest = listing.split("## aichat_create_conversation_v2", 1)
    v2 = rest.split("## aichat_create_message", 1)[0]
    assert {line[2:] for line in v1.splitlines() if line.startswith("- ")} == set(
        get_args(AiChatModel)
    )
    assert {line[2:] for line in v2.splitlines() if line.startswith("- ")} == set(
        get_args(AiChatV2Model)
    )
    assert "gpt-6-astra" in get_args(AiChatV2Model)


@pytest.mark.asyncio
@pytest.mark.parametrize("model", ["gpt-6.3-astra", "glm-5.4", "glm-5.3-flash", "glm-5.3-flashx"])
async def test_v2_dispatch_preserves_public_model(monkeypatch, model):
    request = AsyncMock(return_value={"answer": "hello"})
    monkeypatch.setattr(chat_tools.client, "create_conversation_v2", request)
    await mcp.call_tool("aichat_create_conversation_v2", {"question": "hello", "model": model})
    assert request.await_args.kwargs["model"] == model
