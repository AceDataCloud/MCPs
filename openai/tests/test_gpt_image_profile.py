"""Exercise the real narrowed MCP dispatch without sending a paid API request."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from mcp.server.fastmcp.exceptions import ToolError
from mcp.shared.memory import create_connected_server_and_client_session

from gpt_image_tools import GPT_IMAGE_MODELS, create_server
from tools import image_tools, tasks_tools


@pytest.mark.asyncio
async def test_profile_initialize_advertises_the_registry_artwork():
    manifest = Path(__file__).resolve().parents[1] / "gpt-image.server.json"
    expected_icons = json.loads(manifest.read_text())["icons"]
    async with create_connected_server_and_client_session(create_server()) as session:
        initialized = await session.initialize()
    icons = initialized.serverInfo.icons or []
    assert [icon.model_dump(exclude_none=True) for icon in icons] == expected_icons


@pytest.mark.asyncio
async def test_profile_only_discovers_image_and_task_tools():
    tools = await create_server().list_tools()
    assert {tool.name for tool in tools} == {
        "gpt_image_generate",
        "gpt_image_edit",
        "gpt_image_get_task",
        "gpt_image_list_tasks",
        "gpt_image_list_models",
    }
    for tool in tools:
        assert tool.annotations and tool.annotations.title
        if tool.name in {"gpt_image_generate", "gpt_image_edit"}:
            assert tool.inputSchema["properties"]["model"]["enum"] == list(GPT_IMAGE_MODELS)
            assert "model" in tool.inputSchema["required"]
            assert "async" in tool.inputSchema["properties"]
            assert "async_" not in tool.inputSchema["properties"]


@pytest.mark.asyncio
@pytest.mark.parametrize("model", ["gpt-image-2", "gpt-image-2:reverse"])
async def test_dispatch_preserves_model_async_and_task_submission(model):
    client = image_tools.client
    response = {"task_id": "existing-fixture", "status": "pending"}
    with patch.object(
        client, "images_generations_async", new=AsyncMock(return_value=response)
    ) as call:
        await create_server().call_tool(
            "gpt_image_generate", {"prompt": "fixture", "model": model, "async": True}
        )
        assert call.call_args.kwargs["model"] == model
        assert call.call_args.kwargs["async"] is True


@pytest.mark.asyncio
@pytest.mark.parametrize("quality", ["xhigh", "max"])
@pytest.mark.parametrize(
    "model",
    [
        "gpt-image-2.5-flare:official",
        "gpt-image-2.6-flare",
        "gpt-image-2.6-sunburst",
        "gpt-image-2.6-sunburst:official",
        "gpt-image-2.6-flare:official",
        "gpt-image-2.5-flare:reverse",
        "gpt-image-2.6-flare:reverse",
        "gpt-image-2.5-sunburst:reverse",
        "gpt-image-2.6-sunburst:reverse",
    ],
)
@pytest.mark.parametrize(
    ("tool_name", "client_method"),
    [("gpt_image_generate", "images_generations_async"), ("gpt_image_edit", "images_edits_async")],
)
async def test_profile_preserves_extended_quality(tool_name, client_method, quality, model):
    server = create_server()
    tool = next(tool for tool in await server.list_tools() if tool.name == tool_name)
    assert {"xhigh", "max"} <= set(tool.inputSchema["properties"]["quality"]["enum"])
    assert model in tool.inputSchema["properties"]["model"]["enum"]
    arguments = {"prompt": "fixture", "model": model, "quality": quality}
    if tool_name == "gpt_image_edit":
        arguments["image"] = "https://example.test/base.png"
    with patch.object(
        image_tools.client, client_method, new=AsyncMock(return_value={"task_id": "same-id"})
    ) as call:
        await server.call_tool(tool_name, arguments)
    assert call.call_args.kwargs["quality"] == quality
    assert call.call_args.kwargs["model"] == arguments["model"]


@pytest.mark.asyncio
async def test_other_models_and_missing_model_fail_before_api():
    with patch.object(image_tools.client, "images_generations_async", new=AsyncMock()) as call:
        for arguments in (
            {"prompt": "fixture", "model": "nano-banana"},
            {"prompt": "fixture", "model": "gpt-image-2.5:reverse"},
            {"prompt": "fixture", "model": "gpt-image-2.6"},
            {"prompt": "fixture", "model": "gpt-image-2.6:reverse"},
            {"prompt": "fixture", "model": "gpt-image-2.6:official"},
            {"prompt": "fixture"},
        ):
            with pytest.raises(ToolError):
                await create_server().call_tool("gpt_image_generate", arguments)
        call.assert_not_awaited()


@pytest.mark.asyncio
async def test_edit_preserves_ordered_image_list_and_public_alias():
    images = ["https://example.test/base.png", "https://example.test/ref.png"]
    with patch.object(
        image_tools.client, "images_edits_async", new=AsyncMock(return_value={"task_id": "same-id"})
    ) as call:
        await create_server().call_tool(
            "gpt_image_edit",
            {"image": images, "prompt": "fixture", "model": "gpt-image-2", "async": True},
        )
        assert call.call_args.kwargs["image"] == images
        assert call.call_args.kwargs["async"] is True


@pytest.mark.asyncio
async def test_static_model_listing_does_not_request_generation():
    with patch.object(image_tools.client, "images_generations_async", new=AsyncMock()) as call:
        content = await create_server().call_tool("gpt_image_list_models", {})
        text = json.dumps(content, default=str)
        for model in (
            "gpt-image-2:reverse",
            "gpt-image-2.5-flare:reverse",
            "gpt-image-2.6-flare:reverse",
            "gpt-image-2.5-sunburst:reverse",
            "gpt-image-2.6-sunburst:reverse",
        ):
            assert model in text
        call.assert_not_awaited()


@pytest.mark.asyncio
async def test_task_query_reuses_same_id_and_preserves_terminal_response():
    response = {
        "id": "original-task",
        "finished_at": "2026-10-18T00:00:00Z",
        "response": {"data": []},
    }
    with patch.object(tasks_tools.client, "tasks", new=AsyncMock(return_value=response)) as call:
        result = await create_server().call_tool("gpt_image_get_task", {"id": "original-task"})
        call.assert_awaited_once_with(action="retrieve", id="original-task")
        assert "original-task" in json.dumps(result, default=str)


@pytest.mark.asyncio
async def test_profile_descriptions_reference_only_registered_task_tools():
    tools = {tool.name: tool for tool in await create_server().list_tools()}
    for name in ("gpt_image_generate", "gpt_image_edit"):
        assert "gpt_image_get_task" in tools[name].description
        assert "openai_get_task" not in tools[name].description
    task = tools["gpt_image_get_task"]
    assert "gpt_image_generate" in task.description
    assert "gpt_image_edit" in task.inputSchema["properties"]["id"]["description"]
    assert "openai_generate_image" not in json.dumps(task.model_dump())


@pytest.mark.asyncio
async def test_profile_task_parameters_match_the_general_task_contract():
    from core.server import mcp

    profile = next(
        tool for tool in await create_server().list_tools() if tool.name == "gpt_image_get_task"
    )
    general = next(tool for tool in await mcp.list_tools() if tool.name == "openai_get_task")
    assert set(profile.inputSchema["properties"]) == set(general.inputSchema["properties"])

    def contract(schema):
        return {key: value for key, value in schema.items() if key not in {"description", "title"}}

    for name in ("id", "trace_id"):
        assert contract(profile.inputSchema["properties"][name]) == contract(
            general.inputSchema["properties"][name]
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("tool_name", "client_method"),
    [("gpt_image_generate", "images_generations_async"), ("gpt_image_edit", "images_edits_async")],
)
async def test_profile_submission_guides_to_registered_tools_without_changing_task_id(
    tool_name, client_method
):
    task_id = "fixture-openai_get_task(keep)-123"
    response = {"task_id": task_id, "note": "openai_get_task is literal response data"}
    arguments = {"prompt": "fixture", "model": "gpt-image-2"}
    if tool_name == "gpt_image_edit":
        arguments["image"] = "https://example.test/base.png"
    server = create_server()
    with patch.object(image_tools.client, client_method, new=AsyncMock(return_value=response)):
        content, _ = await server.call_tool(tool_name, arguments)
    payload = json.loads(content[0].text)
    guidance = payload["mcp_async_submission"]
    names = {tool.name for tool in await server.list_tools()}
    assert payload["task_id"] == task_id and payload["note"] == response["note"]
    assert guidance["poll_tool"] == "gpt_image_get_task" in names
    assert guidance["batch_poll_tool"] == "gpt_image_list_tasks" in names
    assert guidance["next_step"].startswith("Call gpt_image_get_task(")
    assert f'id="{task_id}"' in guidance["next_step"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("tool_name", "client_method"),
    [("gpt_image_generate", "images_generations_async"), ("gpt_image_edit", "images_edits_async")],
)
async def test_profile_preserves_synchronous_image_result(tool_name, client_method):
    response = {"created": 123, "data": [{"url": "https://example.test/result.png"}]}
    arguments = {"prompt": "fixture", "model": "gpt-image-2", "async": False}
    if tool_name == "gpt_image_edit":
        arguments["image"] = "https://example.test/base.png"
    with patch.object(image_tools.client, client_method, new=AsyncMock(return_value=response)):
        content, _ = await create_server().call_tool(tool_name, arguments)
    assert json.loads(content[0].text) == response


@pytest.mark.asyncio
@pytest.mark.parametrize("outcome", ["pending", "success", "failure"])
async def test_profile_task_guidance_preserves_terminal_response(outcome):
    task_id = "fixture-openai_get_task(keep)-123"
    response = (
        None
        if outcome == "pending"
        else (
            {"success": True, "data": [{"url": "https://example.test/result.png"}]}
            if outcome == "success"
            else {"success": False, "error": {"message": "fixture failure"}}
        )
    )
    record = {
        "id": task_id,
        "finished_at": None if outcome == "pending" else 123.0,
        "response": response,
    }
    with (
        patch.object(tasks_tools.client, "tasks", new=AsyncMock(return_value=record)),
        patch.object(tasks_tools.asyncio, "sleep", new=AsyncMock()),
    ):
        content, _ = await create_server().call_tool("gpt_image_get_task", {"id": task_id})
    payload = json.loads(content[0].text)
    guidance = payload["mcp_task_polling"]
    assert payload["id"] == task_id and payload["response"] == response
    assert guidance["poll_tool"] == "gpt_image_get_task"
    assert guidance["batch_poll_tool"] == "gpt_image_list_tasks"
    assert guidance["should_poll"] is (outcome == "pending")
    assert guidance["is_complete"] is (outcome == "success")
    assert guidance["is_failed"] is (outcome == "failure")
    if outcome == "pending":
        assert f'gpt_image_get_task(id="{task_id}")' in guidance["next_step"]


@pytest.mark.asyncio
async def test_profile_guidance_does_not_change_general_openai_server():
    import asyncio

    from core.server import mcp

    with patch.object(
        image_tools.client,
        "images_generations_async",
        new=AsyncMock(return_value={"task_id": "t-1"}),
    ):
        profile, general = await asyncio.gather(
            create_server().call_tool(
                "gpt_image_generate", {"prompt": "fixture", "model": "gpt-image-2"}
            ),
            mcp.call_tool("openai_generate_image", {"prompt": "fixture", "model": "gpt-image-2"}),
        )
    assert (
        json.loads(profile[0][0].text)["mcp_async_submission"]["poll_tool"] == "gpt_image_get_task"
    )
    assert json.loads(general[0][0].text)["mcp_async_submission"]["poll_tool"] == "openai_get_task"


@pytest.mark.asyncio
async def test_profile_protocol_polls_the_original_task_until_terminal_result():
    task_id = "protocol-fixture-123"
    pending = {"id": task_id, "finished_at": None, "response": None}
    finished = {
        "id": task_id,
        "finished_at": 123.0,
        "response": {"success": True, "data": [{"url": "https://example.test/result.png"}]},
    }
    with (
        patch.object(
            image_tools.client,
            "images_generations_async",
            new=AsyncMock(return_value={"task_id": task_id}),
        ),
        patch.object(
            tasks_tools.client, "tasks", new=AsyncMock(side_effect=[pending, finished])
        ) as tasks,
        patch.object(tasks_tools.asyncio, "sleep", new=AsyncMock()),
    ):
        async with create_connected_server_and_client_session(create_server()) as session:
            await session.initialize()
            submitted = await session.call_tool(
                "gpt_image_generate", {"prompt": "fixture", "model": "gpt-image-2"}
            )
            submission = json.loads(submitted.content[0].text)
            poll_tool = submission["mcp_async_submission"]["poll_tool"]
            assert poll_tool == "gpt_image_get_task"
            first = await session.call_tool(poll_tool, {"id": task_id})
            waiting = json.loads(first.content[0].text)
            assert waiting["mcp_task_polling"]["should_poll"] is True
            second = await session.call_tool(
                waiting["mcp_task_polling"]["poll_tool"], {"id": task_id}
            )
            terminal = json.loads(second.content[0].text)
    assert terminal["id"] == task_id and terminal["response"] == finished["response"]
    assert terminal["mcp_task_polling"]["should_poll"] is False
    assert tasks.await_count == 2
    assert [call.kwargs for call in tasks.await_args_list] == [
        {"action": "retrieve", "id": task_id},
        {"action": "retrieve", "id": task_id},
    ]
