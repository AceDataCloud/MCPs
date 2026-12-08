"""Google Search public parameters and synchronous results without paid calls."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest
from lfx_acedatacloud_google_search.components.acedatacloud.google_search import (
    GoogleSearchComponent,
)
from lfx_acedatacloud_google_search.components.base import _payload
from lfx_acedatacloud_google_search.specs import SERVICES


def request(**values: object) -> tuple[str, dict, dict]:
    return _payload(SERVICES["google_search"], SimpleNamespace(**values))


def test_legacy_defaults_and_valid_boundaries() -> None:
    path, body, _ = request(query=" Langflow ")
    assert path == "/serp/google"
    assert body == {"query": "Langflow", "type": "search", "number": 3, "page": 1}
    _, body, _ = request(query="x" * 2048, number=100, page=100, country="u" * 32)
    assert len(body["query"]) == 2048
    assert body["number"] == body["page"] == 100


@pytest.mark.parametrize(
    ("search_type", "response_key", "filters"),
    [
        ("search", "organic", {"range": "qdr:w"}),
        ("images", "images", {"image_size": "4mp"}),
        ("news", "news", {"range": "d"}),
        ("maps", "maps", {}),
        ("places", "places", {}),
        ("videos", "videos", {}),
        ("search", "organic", {"resolve_links": True}),
        ("news", "news", {"resolve_links": False}),
        ("images", "images", {"resolve_links": True}),
        ("maps", "maps", {"resolve_links": True}),
        ("places", "places", {"resolve_links": True}),
        ("videos", "videos", {"resolve_links": True}),
    ],
)
def test_all_search_types_make_one_request_and_preserve_results(
    monkeypatch: pytest.MonkeyPatch, search_type: str, response_key: str, filters: dict
) -> None:
    calls = []
    response = {
        response_key: [{"title": "Example", "link": "https://example.org/result"}],
        "cost": {"amount": 0.01, "currency": "credit"},
    }

    async def transport(path: str, key: str, body: dict, **_: object) -> dict:
        assert key == "fixture-only"
        calls.append((path, body.copy()))
        return response

    monkeypatch.setattr("lfx_acedatacloud_google_search.components.base.post_json", transport)
    component = GoogleSearchComponent()
    component.api_key = "fixture-only"
    component.query = " Langflow "
    component.type = search_type
    component.extra_parameters = filters
    result = asyncio.run(component.run()).data
    assert result["status"] == "succeeded"
    assert result["task_id"] == ""
    assert result["result"] == response
    assert calls == [
        (
            "/serp/google",
            {
                "query": "Langflow",
                "type": search_type,
                "number": 3,
                "page": 1,
                **filters,
            },
        )
    ]


@pytest.mark.parametrize(
    ("values", "message"),
    [
        ({"query": "x" * 2049}, "1 to 2048"),
        ({"query": "x", "number": 0}, "1 to 100"),
        ({"query": "x", "number": 101}, "1 to 100"),
        ({"query": "x", "number": True}, "1 to 100"),
        ({"query": "x", "page": 101}, "1 to 100"),
        ({"query": "x", "type": "shopping"}, "supported Google Search type"),
        ({"query": "x", "country": "x" * 33}, "32 characters"),
        ({"query": "x", "language": "x" * 33}, "32 characters"),
        ({"query": "x", "extra_parameters": {"range": "invalid"}}, "time range"),
        ({"query": "x", "extra_parameters": {"resolve_links": "true"}}, "boolean"),
        ({"query": "x", "extra_parameters": {"resolve_links": 1}}, "boolean"),
        (
            {
                "query": "x",
                "type": "images",
                "extra_parameters": {"image_size": "giant"},
            },
            "image size",
        ),
        (
            {"query": "x", "extra_parameters": {"image_size": "large"}},
            "only to image search",
        ),
    ],
)
def test_invalid_values_are_rejected_before_submission(values: dict, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        request(**values)


def test_invalid_values_do_not_reach_transport(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []

    async def transport(path: str, key: str, body: dict, **_: object) -> dict:
        calls.append((path, key, body))
        return {}

    monkeypatch.setattr("lfx_acedatacloud_google_search.components.base.post_json", transport)
    component = GoogleSearchComponent()
    component.api_key = "fixture-only"
    component.query = "Langflow"
    component.number = 101
    with pytest.raises(ValueError, match="1 to 100"):
        asyncio.run(component.run())
    assert not calls
