"""Unit tests for search tools."""

import json

import pytest

from tools.search_tools import (
    mcp,
    serp_google_images,
    serp_google_maps,
    serp_google_news,
    serp_google_places,
    serp_google_search,
    serp_google_videos,
)


@pytest.mark.asyncio
async def test_serp_google_search_passes_image_size_and_year_range(monkeypatch):
    """serp_google_search should forward docs-supported image_size and qdr:y."""
    captured: dict = {}

    async def mock_search(**kwargs):
        captured.update(kwargs)
        return {"images": []}

    monkeypatch.setattr("tools.search_tools.client.search", mock_search)

    result = await serp_google_search(
        query="aurora",
        search_type="images",
        time_range="qdr:y",
        image_size="20mp",
    )

    assert json.loads(result) == {"images": []}
    assert captured["query"] == "aurora"
    assert captured["type"] == "images"
    assert captured["range"] == "qdr:y"
    assert captured["image_size"] == "20mp"


@pytest.mark.asyncio
async def test_serp_google_images_passes_image_size(monkeypatch):
    """serp_google_images should pass image_size to base search tool."""
    captured: dict = {}

    async def mock_search(**kwargs):
        captured.update(kwargs)
        return {"images": []}

    monkeypatch.setattr("tools.search_tools.client.search", mock_search)

    await serp_google_images(query="mountains", image_size="large")

    assert captured["query"] == "mountains"
    assert captured["type"] == "images"
    assert captured["image_size"] == "large"


@pytest.mark.asyncio
async def test_serp_google_search_rejects_image_size_for_non_image_search(monkeypatch):
    """image_size is rejected unless the requested search type is images."""
    monkeypatch.setattr(
        "tools.search_tools.client.search",
        pytest.fail,
    )

    result = await serp_google_search(
        query="aurora",
        search_type="search",
        image_size="large",
    )

    assert json.loads(result) == {
        "error": "Error performing search",
        "message": "image_size is only valid when search_type is 'images'",
    }


@pytest.mark.asyncio
async def test_serp_google_search_schema_matches_openapi_constraints():
    """The MCP schema enforces the OpenAPI request-field limits."""
    tool = next(tool for tool in await mcp.list_tools() if tool.name == "serp_google_search")
    properties = tool.inputSchema["properties"]

    assert properties["query"]["minLength"] == 1
    assert properties["query"]["maxLength"] == 2048
    assert properties["query"]["pattern"] == r".*\S.*"

    for field in ("country", "language"):
        assert properties[field]["anyOf"][0]["minLength"] == 1
        assert properties[field]["anyOf"][0]["maxLength"] == 32

    for field in ("number", "page"):
        assert properties[field]["anyOf"][0]["minimum"] == 1
        assert properties[field]["anyOf"][0]["maximum"] == 100


@pytest.mark.parametrize(
    ("search", "search_type"),
    [
        (serp_google_search, "search"),
        (serp_google_images, "images"),
        (serp_google_news, "news"),
        (serp_google_videos, "videos"),
        (serp_google_places, "places"),
        (serp_google_maps, "maps"),
    ],
)
@pytest.mark.parametrize("resolve_links", [None, False, True])
async def test_resolve_links_is_opt_in_and_preserves_response(
    monkeypatch, search, search_type, resolve_links
):
    from unittest.mock import AsyncMock

    response = {
        "organic": [
            {"link": "https://docs.python.org/3/library/tomllib.html", "title": "tomllib"},
            {"link": "https://www.google.com/url?q=https://example.org/unresolved"},
        ],
        "trace_id": "fixture-only",
    }
    request = AsyncMock(return_value=response)
    monkeypatch.setattr("tools.search_tools.client.search", request)
    options = {} if resolve_links is None else {"resolve_links": resolve_links}

    result = await search(query="tomllib", **options)

    expected = {"query": "tomllib", "type": search_type}
    if resolve_links:
        expected["resolve_links"] = True
    request.assert_awaited_once_with(**expected)
    assert json.loads(result) == response


async def test_all_search_schemas_expose_optional_boolean_link_resolution():
    tools = [tool for tool in await mcp.list_tools() if tool.name.startswith("serp_google_")]
    assert len(tools) == 6
    for tool in tools:
        schema = tool.inputSchema["properties"]["resolve_links"]
        assert schema["type"] == "boolean"
        assert schema["default"] is False
        assert "resolve_links" not in tool.inputSchema.get("required", [])
        assert "2 seconds per page" in schema["description"]
        assert "original values" in schema["description"]


@pytest.mark.parametrize("value", ["true", 1, None])
async def test_mcp_rejects_non_boolean_link_resolution(monkeypatch, value):
    from mcp.server.fastmcp.exceptions import ToolError

    monkeypatch.setattr("tools.search_tools.client.search", pytest.fail)
    with pytest.raises(ToolError, match="valid boolean"):
        await mcp.call_tool("serp_google_search", {"query": "tomllib", "resolve_links": value})


async def test_usage_guide_describes_link_resolution():
    from tools.info_tools import serp_get_usage_guide

    guide = await serp_get_usage_guide()
    assert "resolve_links: Boolean, default false" in guide
    assert "2 seconds per page" in guide
    assert "unresolved links keep their original values" in guide
