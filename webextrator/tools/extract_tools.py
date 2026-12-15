"""Extract and render tools for WebExtrator API."""

import json
from typing import Annotated, cast

from mcp.types import ToolAnnotations
from pydantic import Field

from core.client import client
from core.exceptions import WebExtraterAPIError, WebExtraterAuthError
from core.server import mcp
from core.types import BlockResource, Cookie, ExpectedType, WaitUntil
from core.utils import format_submission_result


@mcp.tool(annotations=ToolAnnotations(title="Extract content from a web page"))
async def webextrator_extract(
    url: Annotated[
        str,
        Field(description="The URL of the web page to extract content from. Required."),
    ],
    expected_type: Annotated[
        ExpectedType | None,
        Field(
            description=(
                "Hint about expected page type. Options: 'product', 'article', 'general'. "
                "Helps the extractor optimize for the content structure."
            )
        ),
    ] = None,
    enable_llm: Annotated[
        bool | None,
        Field(
            description=(
                "Enable LLM-based semantic normalization for richer structured output. "
                "Default is false."
            )
        ),
    ] = None,
    wait_until: Annotated[
        WaitUntil | None,
        Field(
            description=(
                "Page load wait condition before extracting. Options: 'load', "
                "'domcontentloaded', 'networkidle', 'commit'. Default is 'load'."
            )
        ),
    ] = None,
    timeout: Annotated[
        int | None,
        Field(
            gt=0,
            description="Page-load timeout in whole seconds (positive integer). Default is 30.",
        ),
    ] = None,
    delay: Annotated[
        int | None,
        Field(ge=0, description="Extra delay in whole seconds after page load before extracting."),
    ] = None,
    wait_for_selector: Annotated[
        str | None,
        Field(description="CSS selector to wait for before extracting content."),
    ] = None,
    block_resources: Annotated[
        list[BlockResource] | None,
        Field(
            description=(
                "Resource types to block during page load to speed up rendering. "
                "Options: 'image', 'font', 'media', 'stylesheet', 'xhr', 'fetch'."
            )
        ),
    ] = None,
    headers: Annotated[
        dict[str, str] | None,
        Field(description="Extra HTTP headers to include with the page request."),
    ] = None,
    cookies: Annotated[
        list[Cookie] | None,
        Field(
            description="Cookies to inject before navigation. Each requires name, value and domain."
        ),
    ] = None,
    bypass_cache: Annotated[
        bool | None,
        Field(
            description="Skip cache reads and fetch a fresh page; the result can still be cached. Default false."
        ),
    ] = None,
    cache_ttl_seconds: Annotated[
        int | None,
        Field(
            ge=0,
            description="Cache lifetime in whole seconds. Set 0 to avoid caching this response; default 3600.",
        ),
    ] = None,
    user_agent: Annotated[
        str | None,
        Field(description="Override the User-Agent header for the page request."),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(
            description=(
                "Callback URL for async processing. If provided, the task runs asynchronously "
                "and results are sent to this URL when complete."
            )
        ),
    ] = None,
    async_: Annotated[
        bool | None,
        Field(
            validation_alias="async",
            description="Whether to process the request asynchronously.",
        ),
    ] = None,
) -> str:
    """Extract structured content from a web page using the WebExtrator API.

    Navigates to the specified URL, renders the page, and extracts structured data
    such as product details, article content, or general page information.

    Use this when:
    - You need to extract structured data from a web page
    - You want product details, article content, or general page data
    - You need LLM-enhanced semantic normalization of extracted content

    Returns:
        By default, the extracted structured content inline. With async=true, a JSON envelope with a `task_id` — poll `webextrator_get_task` until it reports `finished_at`, then read the extracted content from its `response`.
    """
    if not url:
        return json.dumps({"error": "Validation Error", "message": "url is required"})

    try:
        result = await client.extract(
            url=url,
            expected_type=expected_type,
            enable_llm=enable_llm,
            wait_until=wait_until,
            timeout=timeout,
            delay=delay,
            wait_for_selector=wait_for_selector,
            block_resources=cast(list[str] | None, block_resources),
            headers=headers,
            cookies=[cookie.model_dump(exclude_none=True) for cookie in cookies]
            if cookies is not None
            else None,
            bypass_cache=bypass_cache,
            cache_ttl_seconds=cache_ttl_seconds,
            user_agent=user_agent,
            callback_url=callback_url,
            async_=async_,
        )

        if not result:
            return json.dumps({"error": "No response received from the API."})

        return format_submission_result(result)

    except WebExtraterAuthError as e:
        return json.dumps({"error": "Authentication Error", "message": e.message})
    except WebExtraterAPIError as e:
        return json.dumps({"error": "API Error", "message": e.message})
    except Exception as e:
        return json.dumps({"error": "Error extracting content", "message": str(e)})


@mcp.tool(annotations=ToolAnnotations(title="Render a web page"))
async def webextrator_render(
    url: Annotated[
        str,
        Field(description="The URL of the web page to render. Required."),
    ],
    wait_until: Annotated[
        WaitUntil | None,
        Field(
            description=(
                "Page load wait condition before capturing HTML. Options: 'load', "
                "'domcontentloaded', 'networkidle', 'commit'. Default is 'load'."
            )
        ),
    ] = None,
    timeout: Annotated[
        int | None,
        Field(
            gt=0,
            description="Page-load timeout in whole seconds (positive integer). Default is 30.",
        ),
    ] = None,
    delay: Annotated[
        int | None,
        Field(
            ge=0, description="Extra delay in whole seconds after page load before capturing HTML."
        ),
    ] = None,
    wait_for_selector: Annotated[
        str | None,
        Field(description="CSS selector to wait for before capturing HTML."),
    ] = None,
    block_resources: Annotated[
        list[BlockResource] | None,
        Field(
            description=(
                "Resource types to block during page load to speed up rendering. "
                "Options: 'image', 'font', 'media', 'stylesheet', 'xhr', 'fetch'."
            )
        ),
    ] = None,
    headers: Annotated[
        dict[str, str] | None,
        Field(description="Extra HTTP headers to include with the page request."),
    ] = None,
    cookies: Annotated[
        list[Cookie] | None,
        Field(
            description="Cookies to inject before navigation. Each requires name, value and domain."
        ),
    ] = None,
    bypass_cache: Annotated[
        bool | None,
        Field(
            description="Skip cache reads and fetch a fresh page; the result can still be cached. Default false."
        ),
    ] = None,
    cache_ttl_seconds: Annotated[
        int | None,
        Field(
            ge=0,
            description="Cache lifetime in whole seconds. Set 0 to avoid caching this response; default 3600.",
        ),
    ] = None,
    user_agent: Annotated[
        str | None,
        Field(description="Override the User-Agent header for the page request."),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(
            description=(
                "Callback URL for async processing. If provided, the task runs asynchronously "
                "and results are sent to this URL when complete."
            )
        ),
    ] = None,
    async_: Annotated[
        bool | None,
        Field(
            validation_alias="async",
            description="Whether to process the request asynchronously.",
        ),
    ] = None,
) -> str:
    """Render a web page and return the fully rendered HTML.

    Uses a headless browser to navigate to the specified URL, waits for JavaScript
    to execute, and returns the final rendered HTML source.

    Use this when:
    - You need the fully rendered HTML of a JavaScript-heavy page
    - You want to inspect the DOM after dynamic content has loaded
    - You need to capture single-page application (SPA) content

    Returns:
        By default, the rendered HTML content inline. With async=true, a JSON
        envelope with a `task_id` — poll `webextrator_get_task` until it reports
        `finished_at`, then read the rendered HTML from its `response`.
    """
    if not url:
        return json.dumps({"error": "Validation Error", "message": "url is required"})

    try:
        result = await client.render(
            url=url,
            wait_until=wait_until,
            timeout=timeout,
            delay=delay,
            wait_for_selector=wait_for_selector,
            block_resources=cast(list[str] | None, block_resources),
            headers=headers,
            cookies=[cookie.model_dump(exclude_none=True) for cookie in cookies]
            if cookies is not None
            else None,
            bypass_cache=bypass_cache,
            cache_ttl_seconds=cache_ttl_seconds,
            user_agent=user_agent,
            callback_url=callback_url,
            async_=async_,
        )

        if not result:
            return json.dumps({"error": "No response received from the API."})

        return format_submission_result(result)

    except WebExtraterAuthError as e:
        return json.dumps({"error": "Authentication Error", "message": e.message})
    except WebExtraterAPIError as e:
        return json.dumps({"error": "API Error", "message": e.message})
    except Exception as e:
        return json.dumps({"error": "Error rendering page", "message": str(e)})
