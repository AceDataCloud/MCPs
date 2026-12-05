"""Verify the hosted profile at the HTTP boundary without sending paid requests."""

import json

import pytest
import respx
from starlette.testclient import TestClient

from core.client import client
from core.gpt_image_http import PUBLIC_HOST, create_app

TOOLS = {
    "gpt_image_generate",
    "gpt_image_edit",
    "gpt_image_get_task",
    "gpt_image_list_tasks",
    "gpt_image_list_models",
}


@pytest.fixture
def remote():
    with TestClient(create_app(), base_url=f"https://{PUBLIC_HOST}") as http:
        yield http


def rpc(remote, method, params=None, *, key="synthetic-key", extra_headers=None):
    headers = {"Accept": "application/json, text/event-stream"}
    if key is not None:
        headers["Authorization"] = f"Bearer {key}"
    headers.update(extra_headers or {})
    return remote.post(
        "/mcp",
        headers=headers,
        json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}},
    )


def test_http_profile_only_exposes_gpt_image(remote):
    card = remote.get("/.well-known/mcp/server-card.json").json()
    assert card["serverInfo"]["name"] == "GPT Image"
    assert card["authentication"] == {"required": True, "schemes": ["bearer"]}
    assert {tool["name"] for tool in card["tools"]} == TOOLS
    result = rpc(remote, "tools/list").json()["result"]
    assert {tool["name"] for tool in result["tools"]} == TOOLS
    assert rpc(remote, "tools/call", {"name": "openai_chat_completion"}).json()["result"]["isError"]
    assert remote.get("/sse", headers={"Authorization": "Bearer synthetic-key"}).status_code == 404
    assert (
        remote.get("/authorize", headers={"Authorization": "Bearer synthetic-key"}).status_code
        == 404
    )


@pytest.mark.parametrize(
    "authorization", [None, "Basic c3ludGhldGlj", "Bearer", "Bearer one two", "Bearer one,two"]
)
def test_transport_rejects_missing_or_malformed_bearer(remote, authorization):
    headers = {"Authorization": authorization} if authorization is not None else {}
    response = rpc(remote, "tools/list", key=None, extra_headers=headers)
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_transport_rejects_duplicate_authorization_headers(remote):
    response = remote.post(
        "/mcp",
        headers=[("Authorization", "Bearer one"), ("Authorization", "Bearer two")],
    )
    assert response.status_code == 401


def test_untrusted_host_and_origin_are_rejected(remote):
    assert rpc(remote, "tools/list", extra_headers={"Host": "untrusted.test"}).status_code == 421
    assert (
        rpc(remote, "tools/list", extra_headers={"Origin": "https://untrusted.test"}).status_code
        == 403
    )


def test_generation_and_task_requests_use_current_callers_key(remote):
    with respx.mock(assert_all_called=True) as gateway:
        generation = gateway.post(f"{client.base_url}/openai/images/generations").respond(
            200, json={"task_id": "original-task", "status": "pending"}
        )
        task = gateway.post(f"{client.base_url}/openai/tasks").respond(
            403, json={"error": {"code": "access_restricted", "message": "Access denied"}}
        )
        generate = {
            "name": "gpt_image_generate",
            "arguments": {"prompt": "fixture", "model": "gpt-image-2", "async": True},
        }
        assert "original-task" in rpc(remote, "tools/call", generate, key="key-one").text
        assert generation.call_count == 1
        assert generation.calls.last.request.headers["Authorization"] == "Bearer key-one"
        assert json.loads(generation.calls.last.request.content)["model"] == "gpt-image-2"

        assert rpc(remote, "tools/call", generate, key=None).status_code == 401
        bad_model = {**generate, "arguments": {**generate["arguments"], "model": "nano-banana"}}
        assert rpc(remote, "tools/call", bad_model).json()["result"]["isError"]
        assert generation.call_count == 1

        poll = {"name": "gpt_image_get_task", "arguments": {"id": "original-task"}}
        denied = rpc(remote, "tools/call", poll, key="key-two").json()["result"]
        assert json.loads(denied["content"][0]["text"])["status_code"] == 403
        assert task.calls.last.request.headers["Authorization"] == "Bearer key-two"
        assert json.loads(task.calls.last.request.content) == {
            "action": "retrieve",
            "id": "original-task",
        }

    discovery = rpc(remote, "tools/call", {"name": "gpt_image_list_models"})
    assert "gpt-image-2" in discovery.text


def test_http_profile_guides_the_client_to_the_original_task_result(remote):
    task_id = "http-fixture-123"
    terminal = {
        "id": task_id,
        "finished_at": 123.0,
        "response": {"success": True, "data": [{"url": "https://example.test/result.png"}]},
    }
    with respx.mock(assert_all_called=True) as gateway:
        generation = gateway.post(f"{client.base_url}/openai/images/generations").respond(
            200, json={"task_id": task_id}
        )
        task = gateway.post(f"{client.base_url}/openai/tasks").respond(200, json=terminal)
        submitted = rpc(
            remote,
            "tools/call",
            {
                "name": "gpt_image_generate",
                "arguments": {"prompt": "fixture", "model": "gpt-image-2", "async": True},
            },
        ).json()["result"]
        submission = json.loads(submitted["content"][0]["text"])
        poll_tool = submission["mcp_async_submission"]["poll_tool"]
        assert poll_tool == "gpt_image_get_task"
        result = rpc(
            remote, "tools/call", {"name": poll_tool, "arguments": {"id": task_id}}
        ).json()["result"]
        payload = json.loads(result["content"][0]["text"])
    assert generation.call_count == task.call_count == 1
    assert json.loads(task.calls.last.request.content) == {"action": "retrieve", "id": task_id}
    assert payload["response"] == terminal["response"]
    assert payload["mcp_task_polling"]["should_poll"] is False
    assert payload["mcp_task_polling"]["poll_tool"] == "gpt_image_get_task"
