import asyncio
from types import SimpleNamespace


def test_acemusic_generation_and_partial_task_keep_public_contract(monkeypatch):
    from lfx_acedatacloud_acemusic.components.acedatacloud.acemusic import (
        AceMusicGenerateComponent,
    )
    from lfx_acedatacloud_acemusic.components.acedatacloud.acemusic_task import (
        AceMusicRetrieveTaskComponent,
    )

    calls = []

    async def post(path, key, body, **_kwargs):
        assert key == "fixture"
        calls.append((path, body))
        if path.endswith("/audios"):
            return {"task_id": "saved"}
        return {
            "id": "saved",
            "finished_at": 1,
            "response": {
                "status": "partial_failed",
                "success": False,
                "data": [
                    {"state": "succeeded", "audio_url": "https://example.com/song.mp3"},
                    {"state": "failed", "audio_url": "https://example.com/preview.mp3"},
                ],
            },
        }

    monkeypatch.setattr("lfx_acedatacloud_acemusic.components.base.post_json", post)
    submit = SimpleNamespace(
        service_name="acemusic",
        api_key="fixture",
        prompt="Folk song",
        model="acemusic-v1.1",
        extra_parameters={"async": True},
    )
    created = asyncio.run(AceMusicGenerateComponent.run(submit))
    read = SimpleNamespace(
        service_name="acemusic",
        api_key="fixture",
        submitted_task=created,
        wait_seconds=0,
    )
    result = asyncio.run(AceMusicRetrieveTaskComponent.run(read)).data
    assert calls == [
        (
            "/acemusic/audios",
            {
                "action": "generate",
                "custom": False,
                "model": "acemusic-v1.1",
                "prompt": "Folk song",
                "async": True,
            },
        ),
        ("/acemusic/tasks", {"action": "retrieve", "id": "saved"}),
    ]
    assert result["status"] == "partial_failed" and result["success"] is False
    assert result["media_urls"] == ["https://example.com/song.mp3"]


def test_unknown_submission_stops_polling_without_reporting_completion():
    from lfx_acedatacloud_acemusic.client import normalize

    result = normalize(
        {
            "id": "saved",
            "trace_id": "trace",
            "state": "submission_unknown",
            "finished_at": None,
            "response": {"error": {"code": "submission_unknown"}},
        },
        service="acemusic",
        retrieved=True,
        requested_task_id="saved",
    )
    assert result["status"] == "submission_unknown"
    assert result["success"] is False
    assert result["trace_id"] == "trace"
    assert result["media_urls"] == []


def test_acemusic_assets_use_explicit_operations_and_never_resubmit_reads(monkeypatch):
    from lfx_acedatacloud_acemusic.components.acedatacloud import acemusic_assets

    calls = []

    async def post(path, key, body):
        assert key == "fixture"
        calls.append((path, body))
        return {"items": [], "count": 0} if body["action"] == "retrieve" else {"task_id": "saved"}

    monkeypatch.setattr(acemusic_assets, "post_json", post)
    component = SimpleNamespace(
        api_key="fixture",
        action="retrieve",
        asset_id="",
        url="",
        asset_type="image",
        page=2,
        page_size=20,
        asset_name="",
    )
    assert asyncio.run(acemusic_assets.AceMusicAssetsComponent.run(component)).data == {
        "items": [],
        "count": 0,
    }
    component.action = "upload"
    component.url = "https://example.org/ref.png"
    assert (
        asyncio.run(acemusic_assets.AceMusicAssetsComponent.run(component)).data["task_id"]
        == "saved"
    )
    assert calls == [
        (
            "/acemusic/assets",
            {"action": "retrieve", "page": 2, "page_size": 20, "type": "image"},
        ),
        (
            "/acemusic/assets",
            {
                "action": "upload",
                "url": "https://example.org/ref.png",
                "type": "image",
                "async": True,
            },
        ),
    ]
