import json
from typing import Any

import httpx
import pytest
from mcp.server.fastmcp.exceptions import ToolError
from respx import MockRouter

from core.server import mcp
from tools import dreamina_generate_video, dreamina_get_task, dreamina_get_tasks

BASE = "https://dreamina.test/dreamina"
IMAGE_URL = "https://assets.test/portrait.png?signature=literal%2Fvalue"
AUDIO_URL = "https://assets.test/audio.wav"
TASK_ID = "00000000-0000-4000-8000-000000000075"


async def test_generation_is_one_async_submission(respx_mock: MockRouter) -> None:
    route = respx_mock.post(f"{BASE}/videos").mock(
        return_value=httpx.Response(200, json={"task_id": TASK_ID})
    )
    assert await dreamina_generate_video(IMAGE_URL, AUDIO_URL, "Look into camera", [IMAGE_URL]) == {
        "task_id": TASK_ID
    }
    assert route.call_count == 1
    request = route.calls.last.request
    assert request.headers["authorization"] == "Bearer test-dreamina-key"
    assert json.loads(request.content) == {
        "image_url": IMAGE_URL,
        "audio_url": AUDIO_URL,
        "model": "omnihuman-1.5",
        "async": True,
        "prompt": "Look into camera",
        "mask_url": [IMAGE_URL],
    }


async def test_read_original_task_pending_then_terminal(respx_mock: MockRouter) -> None:
    pending: dict[str, Any] = {"id": TASK_ID, "finished_at": None}
    finished = {
        "id": TASK_ID,
        "finished_at": 1,
        "response": {"success": True, "data": {"video_url": "https://assets.test/output.mp4"}},
    }
    route = respx_mock.post(f"{BASE}/tasks").mock(
        side_effect=[httpx.Response(200, json=pending), httpx.Response(200, json=finished)]
    )
    assert await dreamina_get_task(task_id=TASK_ID) == pending
    assert await dreamina_get_task(task_id=TASK_ID) == finished
    assert [json.loads(call.request.content) for call in route.calls] == [
        {"action": "retrieve", "id": TASK_ID}
    ] * 2


async def test_lookup_trace_and_not_found(respx_mock: MockRouter) -> None:
    record = {
        "id": TASK_ID,
        "trace_id": "trace-fixture",
        "response": {"success": False},
        "finished_at": 1,
    }
    route = respx_mock.post(f"{BASE}/tasks").mock(
        side_effect=[httpx.Response(200, json=record), httpx.Response(200, json={})]
    )
    assert await dreamina_get_task(trace_id="trace-fixture") == record
    assert await dreamina_get_task(task_id="unknown") == {}
    assert json.loads(route.calls[0].request.content) == {
        "action": "retrieve",
        "trace_id": "trace-fixture",
    }


async def test_batch_selects_existing_task_ids(respx_mock: MockRouter) -> None:
    expected = {"items": [{"id": TASK_ID}], "count": 1}
    route = respx_mock.post(f"{BASE}/tasks").mock(return_value=httpx.Response(200, json=expected))
    assert await dreamina_get_tasks([TASK_ID, "missing"]) == expected
    assert json.loads(route.calls.last.request.content) == {
        "action": "retrieve_batch",
        "ids": [TASK_ID, "missing"],
    }


async def test_mismatch_and_input_error(respx_mock: MockRouter) -> None:
    route = respx_mock.post(f"{BASE}/tasks").mock(
        return_value=httpx.Response(200, json={"id": "different"})
    )
    with pytest.raises(ToolError, match="different task"):
        await dreamina_get_task(task_id=TASK_ID)
    with pytest.raises(ToolError, match="exactly one"):
        await dreamina_get_task(task_id=TASK_ID, trace_id="trace-fixture")
    assert route.call_count == 1


@pytest.mark.parametrize("status", [403, 429, 500])
async def test_submission_preserves_status_without_retry(
    respx_mock: MockRouter, status: int
) -> None:
    route = respx_mock.post(f"{BASE}/videos").mock(
        return_value=httpx.Response(status, json={"error": {"message": "fixture"}})
    )
    with pytest.raises(ToolError, match=f"HTTP {status}"):
        await dreamina_generate_video(IMAGE_URL, AUDIO_URL)
    assert route.call_count == 1


async def test_timeout_reminds_to_find_original_request(respx_mock: MockRouter) -> None:
    route = respx_mock.post(f"{BASE}/videos").mock(side_effect=httpx.ReadTimeout("fixture"))
    with pytest.raises(ToolError, match="Check the original request history"):
        await dreamina_generate_video(IMAGE_URL, AUDIO_URL)
    assert route.call_count == 1


async def test_invalid_media_url_and_tool_annotations(respx_mock: MockRouter) -> None:
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    assert set(tools) == {"dreamina_generate_video", "dreamina_get_task", "dreamina_get_tasks"}
    annotations = tools["dreamina_generate_video"].annotations
    assert (
        annotations is not None
        and annotations.readOnlyHint is False
        and annotations.idempotentHint is False
    )
    assert tools["dreamina_get_task"].annotations is not None
    assert tools["dreamina_get_task"].annotations.readOnlyHint is True
    with pytest.raises(ToolError):
        await mcp.call_tool(
            "dreamina_generate_video", {"image_url": "file:///portrait.png", "audio_url": AUDIO_URL}
        )
    assert respx_mock.calls.call_count == 0
