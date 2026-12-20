"""Contract coverage and security boundaries for fixed management operations."""

import base64
import json
import re
from unittest.mock import AsyncMock

import httpx
import pytest
import respx
from mcp.server.fastmcp.exceptions import ToolError

from contracts.management_surface import BACKEND_OPERATIONS, SURFACE_TOOLS
from contracts.platform_operations import OPERATIONS
from core.client import set_request_api_token
from core.server import mcp
from core.visibility import list_visible_tools
from tools.management_tools import REGISTERED_TOOLS

API = "https://platform.acedata.cloud/api/v1"


def test_complete_backend_coverage_has_no_unclassified_business_routes():
    assert len(BACKEND_OPERATIONS) > 400
    assert len(SURFACE_TOOLS) > 350
    contract = {operation.tool for operation in OPERATIONS if operation.tool}
    for route in BACKEND_OPERATIONS:
        assert route["coverage"] in {"covered", "excluded"}
        if route["coverage"] == "covered":
            assert route["tool"] in contract
        else:
            assert route["rationale"]
    assert not any(
        "/events/tencent/" in s["path"] or "/webhook/" in s["path"] for s in SURFACE_TOOLS
    )
    assert all(re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}", s["name"]) for s in SURFACE_TOOLS)
    assert not any("blog_editor" in operation.required_permissions for operation in OPERATIONS)


@respx.mock
async def test_every_new_write_preview_has_zero_http_calls_and_masks_secrets():
    for spec in SURFACE_TOOLS:
        if not spec["confirm"]:
            continue
        result = await REGISTERED_TOOLS[spec["name"]](
            **dict.fromkeys(spec["path_parameters"], "identifier")
        )
        assert json.loads(result)["status"] == "confirmation_required"
    name = "acedatacloud_create_configuration_providers"
    result = json.loads(
        await REGISTERED_TOOLS[name](domain="llm", api_key="secret-do-not-disclose")
    )
    assert "secret-do-not-disclose" not in json.dumps(result)
    assert not respx.calls


@respx.mock
async def test_confirmed_fixed_routes():
    route = respx.patch(f"{API}/feature-flags/test-id").mock(
        return_value=httpx.Response(200, json={"enabled": True})
    )
    await REGISTERED_TOOLS["acedatacloud_update_feature_flags_id"](
        id="test-id", enabled=True, confirm=True
    )
    assert json.loads(route.calls.last.request.content) == {"enabled": True}
    assert route.calls.last.request.headers["authorization"].startswith("Bearer ")


@respx.mock
async def test_canonical_model_list_uses_health_contract_and_versioned_alias_is_not_callable():
    payload = {"data": [{"model": "test-model", "status": "degraded", "latency": 1.5}]}
    current_route = respx.get(f"{API}/admin/upstreams/llm/models/").mock(
        return_value=httpx.Response(200, json=payload)
    )
    legacy_route = respx.get(f"{API}/admin/upstreams/llm/models-v2/").mock(
        return_value=httpx.Response(200, json=payload)
    )
    arguments = {
        "domain": "llm",
        "q": "test-model",
        "status": "attention",
        "provider": "test-provider",
    }
    current_content, _ = await mcp.call_tool("acedatacloud_list_configuration_models", arguments)
    with pytest.raises(ToolError, match="Unknown tool"):
        await mcp.call_tool("acedatacloud_list_configuration_models_v2", arguments)
    assert "acedatacloud_list_configuration_models_v2" not in REGISTERED_TOOLS
    assert json.loads(current_content[0].text) == payload
    assert current_route.call_count == 1
    assert legacy_route.call_count == 0
    expected_query = {
        "q": "test-model",
        "status": "attention",
        "provider": "test-provider",
    }
    assert dict(current_route.calls.last.request.url.params) == expected_query


@respx.mock
async def test_retired_ace_snapshot_tools_are_not_registered_or_callable():
    retired = {
        "acedatacloud_list_admin_ace_snapshots",
        "acedatacloud_create_admin_ace_snapshots_preview",
        "acedatacloud_create_admin_ace_snapshots_publish",
        "acedatacloud_list_admin_ace_snapshots_entries",
        "acedatacloud_get_admin_ace_snapshots_snapshot_id",
        "acedatacloud_delete_admin_ace_snapshots_snapshot_id",
    }
    assert not retired & REGISTERED_TOOLS.keys()
    assert not retired & {tool.name for tool in await mcp.list_tools()}
    assert not any(
        route["path"].startswith("/admin/ace-snapshots/") for route in BACKEND_OPERATIONS
    )
    for name in retired:
        with pytest.raises(ToolError, match="Unknown tool"):
            await mcp.call_tool(name, {"snapshot_id": "test", "confirm": True})
    assert not respx.calls


@respx.mock
@pytest.mark.parametrize(
    "eligibility",
    [
        {"eligible": False, "max_amount": 0, "reason": "recharge_required"},
        {
            "eligible": False,
            "max_amount": 0,
            "unit": "Credit",
            "source_expires_at": None,
            "reason": "insufficient_balance",
        },
        {
            "eligible": True,
            "max_amount": 20,
            "unit": "Credit",
            "source_expires_at": None,
            "reason": None,
        },
        {
            "eligible": True,
            "max_amount": 20,
            "unit": "Credit",
            "source_expires_at": "2027-01-10T00:00:00Z",
            "reason": None,
        },
    ],
)
async def test_recharge_card_eligibility_preserves_backend_transferable_amount(eligibility):
    application_id = "eaa18d3a-6ed9-40dd-8e73-5d6c67e00cc0"
    route = respx.get(f"{API}/applications/{application_id}/recharge-card-eligibility/").mock(
        return_value=httpx.Response(200, json=eligibility)
    )
    content, _ = await mcp.call_tool(
        "acedatacloud_get_applications_recharge_card_eligibility", {"id": application_id}
    )
    assert route.call_count == 1
    assert json.loads(content[0].text) == eligibility


@respx.mock
async def test_actual_mcp_schema_validates_required_allocation_fields():
    with pytest.raises(ToolError):
        await mcp.call_tool(
            "acedatacloud_create_recharge_cards_allocations", {"quantity": 1, "confirm": True}
        )
    assert not respx.calls


@respx.mock
@pytest.mark.parametrize("theme", [None, "ribbon", "blossom", "dawn", "confetti"])
async def test_recharge_card_cover_themes_preserve_confirmation_and_backend_default(
    theme,
):
    arguments = {
        "application_id": "eaa18d3a-6ed9-40dd-8e73-5d6c67e00cc0",
        "amount_per_card": "1.000",
        "quantity": 1,
        "expires_at": "2026-10-10T09:00:00+08:00",
        "idempotency_key": "cover-theme-test",
    }
    if theme is not None:
        arguments["theme_id"] = theme
    preview, _ = await mcp.call_tool("acedatacloud_create_recharge_cards_allocations", arguments)
    target = json.loads(preview[0].text)
    assert target["status"] == "confirmation_required"
    assert target["target"]["body"] == arguments
    assert not respx.calls
    route = respx.post(f"{API}/recharge-cards/allocations/").mock(
        return_value=httpx.Response(201, json={})
    )
    await mcp.call_tool(
        "acedatacloud_create_recharge_cards_allocations", {**arguments, "confirm": True}
    )
    assert json.loads(route.calls.last.request.content) == arguments


@respx.mock
@pytest.mark.parametrize(
    "theme", ["classic", "aurora", "ocean", "festival", "garden", "night", "unknown"]
)
@pytest.mark.parametrize("confirm", [False, True])
async def test_retired_or_unknown_recharge_card_theme_is_rejected_before_http(theme, confirm):
    with pytest.raises(ToolError):
        await mcp.call_tool(
            "acedatacloud_create_recharge_cards_allocations",
            {
                "application_id": "test",
                "amount_per_card": "1",
                "quantity": 1,
                "expires_at": "2026-10-10T09:00:00+08:00",
                "idempotency_key": "cover-theme-test",
                "theme_id": theme,
                "confirm": confirm,
            },
        )
    assert not respx.calls


async def test_recharge_card_creation_schema_advertises_only_creatable_themes():
    spec = next(
        item
        for item in SURFACE_TOOLS
        if item["name"] == "acedatacloud_create_recharge_cards_allocations"
    )
    theme = spec["body_schema"]["properties"]["theme_id"]
    assert theme["default"] == "ribbon"
    assert "theme_id" not in spec["body_schema"]["required"]
    tool = next(
        item
        for item in await mcp.list_tools()
        if item.name == "acedatacloud_create_recharge_cards_allocations"
    )
    choices = tool.inputSchema["properties"]["theme_id"]["anyOf"]
    assert (
        next(item["enum"] for item in choices if "enum" in item)
        == theme["enum"]
        == ["ribbon", "blossom", "dawn", "confetti"]
    )


@respx.mock
@pytest.mark.parametrize("theme", ["classic", "aurora", "ocean", "festival", "garden", "night"])
@pytest.mark.parametrize("view", ["list", "owner", "share"])
async def test_existing_recharge_card_reads_preserve_legacy_cover_theme(theme, view):
    paths = {
        "list": ("acedatacloud_list_recharge_cards_allocations", "/", {}),
        "owner": (
            "acedatacloud_get_recharge_cards_allocations_id",
            "/card-1/",
            {"id": "card-1"},
        ),
        "share": (
            "acedatacloud_get_recharge_cards_allocations_token",
            "/card-1/share-token/",
            {"id": "card-1", "token": "share-token"},
        ),
    }
    name, suffix, arguments = paths[view]
    allocation = {"theme_id": theme}
    payload = [allocation] if view == "list" else allocation
    route = respx.get(f"{API}/recharge-cards/allocations{suffix}").mock(
        return_value=httpx.Response(200, json=payload)
    )
    content, _ = await mcp.call_tool(name, arguments)
    assert json.loads(content[0].text) == payload
    assert route.call_count == 1
    if view == "share":
        assert "authorization" not in route.calls.last.request.headers


@respx.mock
@pytest.mark.parametrize(
    "name,method,path,arguments",
    [
        (
            "acedatacloud_create_site_home_sections",
            "POST",
            "/site-home-sections/",
            {"site": "site-1", "kind": "website", "title": "Website", "body": API},
        ),
        (
            "acedatacloud_replace_site_home_sections_id",
            "PUT",
            "/site-home-sections/section-1/",
            {"id": "section-1", "kind": "website", "title": "Website", "body": API},
        ),
        (
            "acedatacloud_update_site_home_sections_id",
            "PATCH",
            "/site-home-sections/section-1/",
            {"id": "section-1"},
        ),
    ],
)
@pytest.mark.parametrize(
    "presentation", [None, {}, {"open_external": False}, {"open_external": True}]
)
async def test_home_section_presentation_preserves_confirmation_and_exact_body(
    name, method, path, arguments, presentation
):
    if presentation is not None:
        arguments = {**arguments, "presentation": presentation}
    preview, _ = await mcp.call_tool(name, arguments)
    target = json.loads(preview[0].text)
    assert target["status"] == "confirmation_required"
    expected_body = {key: value for key, value in arguments.items() if key != "id"}
    assert target["target"]["body"] == expected_body
    assert not respx.calls

    route = respx.request(method, f"{API}{path}").mock(return_value=httpx.Response(200, json={}))
    await mcp.call_tool(name, {**arguments, "confirm": True})
    assert json.loads(route.calls.last.request.content) == expected_body


@respx.mock
@pytest.mark.parametrize(
    "presentation", [[], "invalid", {"future_flag": True}, {"open_external": "invalid"}]
)
async def test_home_section_presentation_rejects_invalid_inputs_before_http(presentation):
    with pytest.raises(ToolError):
        await mcp.call_tool(
            "acedatacloud_update_site_home_sections_id",
            {"id": "section-1", "presentation": presentation, "confirm": True},
        )
    assert not respx.calls


@respx.mock
@pytest.mark.parametrize("public", [False, True])
async def test_home_section_reads_preserve_presentation(public):
    section = {"id": "section-1", "kind": "website", "presentation": {"open_external": False}}
    path = "/site-home-sections/public/" if public else "/site-home-sections/section-1/"
    payload = [section] if public else section
    route = respx.get(f"{API}{path}").mock(return_value=httpx.Response(200, json=payload))
    name = (
        "acedatacloud_list_site_home_sections_public"
        if public
        else "acedatacloud_get_site_home_sections_id"
    )
    arguments = {} if public else {"id": "section-1"}
    content, _ = await mcp.call_tool(name, arguments)
    assert json.loads(content[0].text) == payload
    if public:
        assert "authorization" not in route.calls.last.request.headers


@respx.mock
async def test_generated_public_reads_do_not_forward_credentials():
    set_request_api_token("platform-private")
    route = respx.get(f"{API}/showcases/").mock(
        return_value=httpx.Response(200, json={"items": []})
    )
    await REGISTERED_TOOLS["acedatacloud_list_showcases"](limit=5)
    assert "authorization" not in route.calls.last.request.headers
    assert route.calls.last.request.url.params["limit"] == "5"


@respx.mock
@pytest.mark.parametrize("region", ["us", None])
async def test_config_preserves_ip_region_and_only_forwards_feature_overrides(region):
    payload = {"features": {"AUTO_RECHARGE_ENABLED": False}, "region": region}
    route = respx.get(f"{API}/config/").mock(return_value=httpx.Response(200, json=payload))
    tool = next(item for item in await mcp.list_tools() if item.name == "acedatacloud_get_config")
    assert "country" not in tool.inputSchema["properties"]
    assert "region" not in tool.inputSchema["properties"]
    content, _ = await mcp.call_tool("acedatacloud_get_config", {"features": "TEST_FLAG=true"})
    assert json.loads(content[0].text) == payload
    assert dict(route.calls.last.request.url.params) == {"features": "TEST_FLAG=true"}
    assert "authorization" not in route.calls.last.request.headers


@respx.mock
@pytest.mark.parametrize("override", [{"country": "GB"}, {"region": "gb"}])
async def test_config_does_not_forward_region_overrides(override):
    payload = {"features": {}, "region": "us"}
    route = respx.get(f"{API}/config/").mock(return_value=httpx.Response(200, json=payload))
    content, _ = await mcp.call_tool("acedatacloud_get_config", override)
    assert json.loads(content[0].text) == payload
    assert not route.calls.last.request.url.params


@respx.mock
async def test_generated_tool_preserves_backend_permission_denial():
    respx.post(f"{API}/email-marketing/admin/campaigns/test-id/send/").mock(
        return_value=httpx.Response(
            403, json={"detail": "Missing required permission: email-marketing:send"}
        )
    )
    result = await REGISTERED_TOOLS["acedatacloud_run_email_campaigns_send"](
        id="test-id", confirm=True
    )
    assert json.loads(result)["error"] == "permission_denied"


@respx.mock
async def test_path_values_are_encoded_and_traversal_rejected():
    result = await REGISTERED_TOOLS["acedatacloud_get_feature_flags_id"](id="../orders")
    assert json.loads(result)["error"] == "validation_error"
    assert not respx.calls


@respx.mock
@pytest.mark.parametrize("amount", ["1", "100", "500", "1000", "5000"])
async def test_recharge_card_denominations_preserve_confirmation_and_csv_download(amount):
    name = "acedatacloud_create_recharge_cards_admin_issue"
    arguments = {"amount": amount, "quantity": 1}
    preview, _ = await mcp.call_tool(name, arguments)
    target = json.loads(preview[0].text)
    assert target["status"] == "confirmation_required"
    assert target["target"]["body"] == arguments
    assert not respx.calls

    csv = f"code,amount\nSECRET-CARD,{amount}\n".encode()
    route = respx.post(f"{API}/recharge-cards/admin/issue/").mock(
        return_value=httpx.Response(
            200,
            content=csv,
            headers={
                "content-type": "text/csv",
                "content-disposition": 'attachment; filename="cards.csv"',
            },
        )
    )
    content, _ = await mcp.call_tool(name, {**arguments, "confirm": True})
    result = json.loads(content[0].text)
    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == arguments
    assert base64.b64decode(result["content_base64"]) == csv
    assert result["filename"] == "cards.csv"


@respx.mock
@pytest.mark.parametrize("amount", ["0", "2", "1.5", "10000"])
@pytest.mark.parametrize("confirm", [False, True])
async def test_unsupported_recharge_card_denomination_is_rejected_before_http(amount, confirm):
    with pytest.raises(ToolError):
        await mcp.call_tool(
            "acedatacloud_create_recharge_cards_admin_issue",
            {"amount": amount, "quantity": 1, "confirm": confirm},
        )
    assert not respx.calls


@respx.mock
async def test_recharge_card_admin_can_filter_one_credit_cards():
    route = respx.get(f"{API}/recharge-cards/admin/").mock(
        return_value=httpx.Response(200, json={"count": 0, "items": []})
    )
    await mcp.call_tool("acedatacloud_list_recharge_cards_admin", {"amount": "1"})
    assert route.calls.last.request.url.params["amount"] == "1"


@respx.mock
@pytest.mark.parametrize("content_type", [None, "application/octet-stream", "image/jpeg"])
async def test_multipart_upload_requires_confirmation_and_uses_file_field(content_type):
    payload = {
        "file_url": "https://cdn.acedata.cloud/uploads/550e8400-e29b-41d4-a716-446655440000.jpg",
        "mime": "image/jpeg",
    }
    route = respx.post(f"{API}/files/").mock(return_value=httpx.Response(200, json=payload))
    args = {
        "filename": "photo.jpg",
        "content_base64": base64.b64encode(b"jpeg").decode(),
    }
    if content_type is not None:
        args["content_type"] = content_type
    tool = REGISTERED_TOOLS["acedatacloud_create_files"]

    preview = json.loads(await tool(**args))
    assert preview["status"] == "confirmation_required"
    assert not route.called

    result = json.loads(await tool(**args, confirm=True))

    assert result == payload
    assert route.call_count == 1
    request = route.calls.last.request
    assert "multipart/form-data" in request.headers["content-type"]
    assert b'name="file"; filename="photo.jpg"' in request.content
    assert f"Content-Type: {content_type or 'application/octet-stream'}".encode() in request.content
    assert b"jpeg" in request.content


@respx.mock
async def test_upload_still_enforces_mcp_size_limit():
    result = json.loads(
        await REGISTERED_TOOLS["acedatacloud_create_files"](
            filename="photo.jpg",
            content_base64=base64.b64encode(b"x" * (2 * 1024 * 1024 + 1)).decode(),
            confirm=True,
        )
    )

    assert result["error"] == "request_too_large"
    assert not respx.calls


async def test_visible_tools_follow_current_account_permissions(monkeypatch):
    set_request_api_token("platform-test")
    subject = {"id": "account", "permissions": ["blog:read", "blog:write"]}
    monkeypatch.setattr("core.visibility.get_request_subject", AsyncMock(return_value=subject))
    names = {tool.name for tool in await list_visible_tools()}
    assert "acedatacloud_create_blog_draft" in names
    assert "acedatacloud_publish_blog_post" not in names
    assert "acedatacloud_approve_blog_post" not in names
    assert "acedatacloud_run_email_campaigns_send" not in names
    subject["permissions"].append("blog:publish")
    names = {tool.name for tool in await list_visible_tools()}
    assert "acedatacloud_publish_blog_post" in names
    assert "acedatacloud_approve_blog_post" in names
    subject["permissions"] = ["blog:read", "blog:publish"]
    names = {tool.name for tool in await list_visible_tools()}
    assert "acedatacloud_approve_blog_post" in names
    assert "acedatacloud_publish_blog_post" not in names
    subject["permissions"] = []
    assert "acedatacloud_create_blog_draft" not in {
        tool.name for tool in await list_visible_tools()
    }


@respx.mock
@pytest.mark.parametrize("permissions", [[], ["orders:read:any"]])
@pytest.mark.parametrize(
    ("user_ids", "allowed"),
    [
        (None, True),
        ([], True),
        (["current-user"], True),
        (["current-user", "current-user"], True),
        (["other-user"], False),
        (["current-user", "other-user"], False),
    ],
)
async def test_account_query_arrays_respect_owner_and_exact_admin_grants(
    monkeypatch, permissions, user_ids, allowed
):
    monkeypatch.setattr(
        "tools.management_tools.get_request_subject",
        AsyncMock(
            return_value={
                "id": "current-user",
                "permissions": permissions,
            }
        ),
    )
    route = respx.get(f"{API}/applications/").mock(
        return_value=httpx.Response(200, json={"items": []})
    )
    arguments = {} if user_ids is None else {"user_id": user_ids}
    content, _ = await mcp.call_tool("acedatacloud_list_applications_detail", arguments)
    result = json.loads(content[0].text)
    if allowed:
        assert route.call_count == 1
        assert route.calls.last.request.url.params.get_list("user_id") == ["current-user"]
    else:
        assert result["error"] == "permission_denied"
        assert not respx.calls


@respx.mock
async def test_exact_cross_account_grant_preserves_multi_user_filter(monkeypatch):
    monkeypatch.setattr(
        "tools.management_tools.get_request_subject",
        AsyncMock(return_value={"id": "current-user", "permissions": ["applications:read:any"]}),
    )
    route = respx.get(f"{API}/applications/").mock(return_value=httpx.Response(200, json={}))
    await mcp.call_tool(
        "acedatacloud_list_applications_detail",
        {"user_id": ["current-user", "other-user"]},
    )
    assert route.call_count == 1
    assert route.calls.last.request.url.params.get_list("user_id") == ["current-user", "other-user"]


@respx.mock
async def test_native_token_creation_discloses_only_the_new_token():
    respx.post(f"{API}/platform-tokens/").mock(
        return_value=httpx.Response(
            201,
            json={
                "token": "platform-new-token",
                "metadata": {"other_token": "secret-sibling-value"},
            },
        )
    )
    result = json.loads(await REGISTERED_TOOLS["acedatacloud_create_platform_tokens"](confirm=True))
    assert result["token"] == "platform-new-token"
    assert result["metadata"]["other_token"] != "secret-sibling-value"
