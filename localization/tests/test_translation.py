"""Verify wire compatibility with the current Localization worker."""

import json
from unittest.mock import patch

import httpx
import pytest
import respx
from mcp.server.fastmcp.exceptions import ToolError

from core.client import LocalizationClient
from tools.localization_tools import localization_translate

API = "https://api.acedata.cloud/localization/translate"


@pytest.mark.asyncio
@respx.mock
async def test_projects_nonblank_string_leaves_in_one_request() -> None:
    original = {"a/b": {"~key": ["Welcome, {name}", 4, True, None, "  "]}}
    reply = {"data": {"/a~1b/~0key/0": "Willkommen, {name}"}, "locale": "de", "model": "gpt-4"}
    route = respx.post(API).mock(return_value=httpx.Response(200, json=reply))
    with patch("tools.localization_tools.client", LocalizationClient(api_token="fixture-key")):
        result = await localization_translate(original, "de", "json", "gpt-4")
    assert route.call_count == 1
    request = route.calls.last.request
    assert request.headers["authorization"] == "Bearer fixture-key"
    assert json.loads(request.content) == {
        "input": {"/a~1b/~0key/0": "Welcome, {name}"},
        "locale": "de",
        "extension": "json",
        "model": "gpt-4",
    }
    assert json.loads(result) == {
        "locale": "de",
        "data": {"a/b": {"~key": ["Willkommen, {name}", 4, True, None, "  "]}},
        "model": "gpt-4",
    }
    assert original["a/b"]["~key"][0] == "Welcome, {name}"


@pytest.mark.asyncio
@respx.mock
async def test_markdown_preserves_text_result_and_default_model() -> None:
    route = respx.post(API).mock(
        return_value=httpx.Response(200, json={"data": {"/text": "# Hallo %s"}, "locale": "de"})
    )
    with patch("tools.localization_tools.client", LocalizationClient(api_token="fixture-key")):
        result = await localization_translate("# Hello %s", "de", "md")
    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == {
        "input": {"/text": "# Hello %s"},
        "locale": "de",
        "extension": "json",
    }
    assert json.loads(result) == {"locale": "de", "data": "# Hallo %s"}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("payload", "error"),
    [
        ({"data": {"/text": "Hallo {name}"}, "locale": "fr"}, "requested locale"),
        ({"data": {"/other": "Hallo {name}"}, "locale": "de"}, "message paths"),
        ({"data": {"/text": "Hallo"}, "locale": "de"}, "supported placeholder"),
    ],
)
@respx.mock
async def test_rejects_mismatched_response(payload: dict, error: str) -> None:
    route = respx.post(API).mock(return_value=httpx.Response(200, json=payload))
    with (
        patch("tools.localization_tools.client", LocalizationClient(api_token="fixture-key")),
        pytest.raises(ToolError, match=error),
    ):
        await localization_translate("Hi {name}", "de", "md")
    assert route.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_rate_limit_has_one_attempt_and_no_raw_response() -> None:
    route = respx.post(API).mock(return_value=httpx.Response(429, text="upstream debug text"))
    with (
        patch("tools.localization_tools.client", LocalizationClient(api_token="fixture-key")),
        pytest.raises(ToolError, match="rate limited") as result,
    ):
        await localization_translate("Hi", "de", "md")
    assert route.call_count == 1
    assert "upstream debug text" not in str(result.value)


@pytest.mark.asyncio
@respx.mock(assert_all_called=False)
async def test_empty_json_fails_before_network() -> None:
    route = respx.post(API).mock(return_value=httpx.Response(200))
    with pytest.raises(ToolError, match="non-empty string"):
        await localization_translate({"values": [False, 43, " ", None]}, "de", "json")
    assert route.call_count == 0
