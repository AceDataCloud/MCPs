"""Guards the GLM model list against the API contract."""

from typing import get_args

import pytest

from core.server import mcp
from core.types import DEFAULT_MODEL, GlmModel
from tools import chat_tools, info_tools

# Mirrors the `model` enum in the GLM chat OpenAPI spec.
SPEC_MODELS = {
    "glm-5.4",
    "glm-5.3-flash",
    "glm-5.3-flashx",
    "glm-5.3",
    "glm-5.2",
    "glm-5",
    "glm-5-turbo",
    "glm-5.1",
    "glm-4.7",
    "glm-4.6",
    "glm-4.5",
    "glm-4.5v",
    "glm-3-turbo",
}


def test_models_match_spec():
    assert set(get_args(GlmModel)) == SPEC_MODELS


def test_default_model_is_selectable():
    assert DEFAULT_MODEL in get_args(GlmModel)


@pytest.mark.asyncio
@pytest.mark.parametrize("model", ["glm-5.4", "glm-5.3-flash", "glm-5.3-flashx"])
async def test_new_glm_models_are_discoverable_and_forwarded_once(monkeypatch, model):
    calls = []

    async def complete(**payload):
        calls.append(payload)
        return {"model": model, "choices": []}

    monkeypatch.setattr(chat_tools.client, "chat_completions", complete)
    assert model in await info_tools.glm_list_models()
    await mcp.call_tool(
        "glm_chat_completions", {"model": model, "messages": [{"role": "user", "content": "Hi"}]}
    )
    assert len(calls) == 1
    assert calls[0]["model"] == model
