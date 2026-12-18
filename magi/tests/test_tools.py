import json

import httpx
import pytest
import respx

from core.client import client
from core.config import settings
from tools import magi_generate_video, magi_get_task, magi_get_tasks_batch


@pytest.mark.asyncio
@respx.mock
async def test_submit_once_then_retrieve(monkeypatch):
    monkeypatch.setattr(settings, "server_url", "")
    monkeypatch.setattr(client, "api_token", "fixture")
    submit = respx.post(
        "https://api.acedata.cloud/magi/videos",
    ).mock(return_value=httpx.Response(200, json={"task_id": "abc"}))
    assert await magi_generate_video(prompt="paper boat", generate_audio=False) == {
        "task_id": "abc"
    }
    record = {
        "id": "abc",
        "response": {
            "success": True,
            "data": {"video_url": "https://example.com/v.mp4"},
        },
    }
    respx.post(
        "https://api.acedata.cloud/magi/tasks", json={"id": "abc", "action": "retrieve"}
    ).mock(return_value=httpx.Response(200, json=record))
    assert await magi_get_task("abc") == record
    respx.post(
        "https://api.acedata.cloud/magi/tasks",
        json={"ids": ["missing", "abc"], "action": "retrieve_batch"},
    ).mock(return_value=httpx.Response(200, json={"count": 2, "items": [None, record]}))
    assert (await magi_get_tasks_batch(["missing", "abc"]))["items"] == [None, record]
    assert submit.call_count == 1
    payload = json.loads(submit.calls[0].request.content)
    assert payload["generate_audio"] is False and payload["async"] is True


@pytest.mark.asyncio
async def test_invalid_mode_rejected_before_submission():
    with pytest.raises(ValueError):
        await magi_generate_video(
            first_frame_url="https://example.com/a",
            audio_urls=["https://example.com/b"],
        )
