"""Admin-only tools for the platform management API.

The backend enforces announcement permissions and site ownership. Like all
mutating tools, they require an explicit ``confirm=True``.
"""

from typing import Annotated, Literal

from mcp.types import ToolAnnotations
from pydantic import Field

from core.client import client
from core.exceptions import PlatformError
from core.server import mcp
from core.utils import confirmation_required, dumps, error_json

InvoiceStatus = Literal[
    "Pending", "Processing", "Issued", "Failed", "Rejected", "Voided", "Cancelled"
]


@mcp.tool(annotations=ToolAnnotations(title="List admin invoices"))
async def acedatacloud_list_admin_invoices(
    status: Annotated[InvoiceStatus | None, Field(description="Optional invoice status.")] = None,
    user_id: Annotated[str | None, Field(description="Optional customer user UUID.")] = None,
    order_id: Annotated[str | None, Field(description="Optional linked order UUID.")] = None,
    limit: Annotated[int, Field(description="Max invoices to return.", ge=1, le=100)] = 50,
    offset: Annotated[int, Field(description="Pagination offset.", ge=0)] = 0,
) -> str:
    """List invoices across accounts with invoices:read:any permission."""
    try:
        return dumps(
            await client.get(
                "/invoices/admin/",
                {
                    "status": status,
                    "user_id": user_id,
                    "order_id": order_id,
                    "limit": limit,
                    "offset": offset,
                },
            )
        )
    except PlatformError as error:
        return error_json(error.code, error.message)


@mcp.tool(annotations=ToolAnnotations(title="Create announcement"))
async def acedatacloud_create_announcement(
    title: Annotated[str, Field(description="Announcement title. Required.")],
    content: Annotated[str, Field(description="Announcement body in Markdown. Required.")],
    rank: Annotated[
        int | None, Field(description="Optional sort weight; higher shows first.")
    ] = None,
    tags: Annotated[list[str] | None, Field(description="Optional tags, e.g. ['product'].")] = None,
    published: Annotated[
        bool, Field(description="Publish immediately (True) or save as draft (False).")
    ] = True,
    confirm: Annotated[bool, Field(description="Must be true to actually publish.")] = False,
) -> str:
    """Publish a platform announcement with announcements:write permission.

    The Chinese content is stored as the source-of-truth and other locales are
    auto-translated by a background job. Requires ``confirm=true``.
    """
    body: dict = {"title": title, "content": content, "published": published}
    if rank is not None:
        body["rank"] = rank
    if tags is not None:
        body["tags"] = tags
    if not confirm:
        return confirmation_required("POST /announcements/admin/ (superuser)", body)
    try:
        result = await client.post("/announcements/admin/", body)
        return dumps(result)
    except PlatformError as error:
        return error_json(error.code, error.message)
