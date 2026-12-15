"""Search tools for Google SERP API."""

import json
from typing import Annotated, Literal

from mcp.types import ToolAnnotations
from pydantic import Field

from core.client import client
from core.exceptions import SerpAPIError, SerpAuthError
from core.server import mcp

SearchQuery = Annotated[
    str,
    Field(min_length=1, max_length=2048, pattern=r".*\S.*"),
]
CountryCode = Annotated[str | None, Field(min_length=1, max_length=32)]
LanguageCode = Annotated[str | None, Field(min_length=1, max_length=32)]
ResultCount = Annotated[int | None, Field(ge=1, le=100)]
PageNumber = Annotated[int | None, Field(ge=1, le=100)]
ResolveLinks = Annotated[
    bool,
    Field(
        strict=True,
        description="Resolve Google redirect links in result link fields to destination URLs. "
        "Default is false. The API waits at most 2 seconds per page; unresolved links "
        "keep their original values.",
    ),
]


@mcp.tool(
    title="Search Google",
    annotations=ToolAnnotations(
        title="Search Google",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    ),
)
async def serp_google_search(
    query: Annotated[
        SearchQuery,
        Field(description="The search query string. Required."),
    ],
    search_type: Annotated[
        Literal["search", "images", "news", "maps", "places", "videos"],
        Field(
            description="Type of search to perform. Options: 'search' (regular web search, default), 'images' (image search), 'news' (news articles), 'maps' (map results), 'places' (local business/place results), 'videos' (video results)."
        ),
    ] = "search",
    country: Annotated[
        CountryCode,
        Field(
            description="Country code for localized results (e.g., 'us', 'cn', 'uk'). Default is 'us'."
        ),
    ] = None,
    language: Annotated[
        LanguageCode,
        Field(
            description="Language code for results (e.g., 'en', 'zh-cn', 'fr'). Default is 'en'."
        ),
    ] = None,
    time_range: Annotated[
        Literal["h", "d", "w", "m", "y", "qdr:h", "qdr:d", "qdr:w", "qdr:m", "qdr:y"] | None,
        Field(
            description="Time filter for results. Options: 'h'/'qdr:h' (past hour), 'd'/'qdr:d' (past day), 'w'/'qdr:w' (past week), 'm'/'qdr:m' (past month), 'y'/'qdr:y' (past year), or None for no time restriction (default)."
        ),
    ] = None,
    image_size: Annotated[
        Literal[
            "large",
            "medium",
            "icon",
            "2mp",
            "4mp",
            "6mp",
            "8mp",
            "10mp",
            "12mp",
            "15mp",
            "20mp",
            "40mp",
            "70mp",
        ]
        | None,
        Field(
            description="Image size filter. Only valid when search_type is 'images'. Options: large, medium, icon, 2mp, 4mp, 6mp, 8mp, 10mp, 12mp, 15mp, 20mp, 40mp, 70mp."
        ),
    ] = None,
    number: Annotated[
        ResultCount,
        Field(
            description="Number of results per page (default: 10). Note: More than 10 results may incur additional credits."
        ),
    ] = None,
    page: Annotated[
        PageNumber,
        Field(description="Page number for pagination (default: 1)."),
    ] = None,
    resolve_links: ResolveLinks = False,
) -> str:
    """Search Google and get structured results using the SERP API.

    Performs a Google search and returns the complete JSON response from the API,
    preserving all available fields and data.

    Args:
        query: The search query string. Required.
        search_type: Type of search to perform. Options:
            - "search": Regular web search (default)
            - "images": Image search
            - "news": News articles
            - "maps": Map results
            - "places": Local business/place results
            - "videos": Video results
        country: Country code for localized results (e.g., "us", "cn", "uk").
            Default is "us".
        language: Language code for results (e.g., "en", "zh-cn", "fr").
            Default is "en".
        time_range: Time filter for results. Options:
            - "qdr:h": Past hour
            - "qdr:d": Past day
            - "qdr:w": Past week
            - "qdr:m": Past month
            - None: No time restriction (default)
        number: Number of results per page (default: 10).
            Note: More than 10 results may incur additional credits.
        page: Page number for pagination (default: 1).

    Returns:
        Complete JSON response from the SERP API containing all available data.

    Example:
        serp_google_search(query="artificial intelligence", search_type="news")
    """
    try:
        if image_size and search_type != "images":
            raise ValueError("image_size is only valid when search_type is 'images'")

        # Build payload
        payload: dict = {"query": query, "type": search_type}

        if country:
            payload["country"] = country
        if language:
            payload["language"] = language
        if time_range:
            payload["range"] = time_range
        if image_size:
            payload["image_size"] = image_size
        if number:
            payload["number"] = number
        if page:
            payload["page"] = page
        if resolve_links:
            payload["resolve_links"] = True

        result = await client.search(**payload)

        if not result:
            return json.dumps({"error": "No results found for your query."})

        return json.dumps(result, ensure_ascii=False, indent=2)

    except SerpAuthError as e:
        return json.dumps({"error": "Authentication Error", "message": e.message})
    except SerpAPIError as e:
        return json.dumps({"error": "API Error", "message": e.message})
    except Exception as e:
        return json.dumps({"error": "Error performing search", "message": str(e)})


@mcp.tool(
    title="Search Google Images",
    annotations=ToolAnnotations(
        title="Search Google Images",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    ),
)
async def serp_google_images(
    query: Annotated[
        SearchQuery,
        Field(description="The search query string for image search. Required."),
    ],
    country: Annotated[
        CountryCode,
        Field(
            description="Country code for localized results (e.g., 'us', 'cn', 'uk'). Default is 'us'."
        ),
    ] = None,
    language: Annotated[
        LanguageCode,
        Field(
            description="Language code for results (e.g., 'en', 'zh-cn', 'fr'). Default is 'en'."
        ),
    ] = None,
    image_size: Annotated[
        Literal[
            "large",
            "medium",
            "icon",
            "2mp",
            "4mp",
            "6mp",
            "8mp",
            "10mp",
            "12mp",
            "15mp",
            "20mp",
            "40mp",
            "70mp",
        ]
        | None,
        Field(
            description="Image size filter for image search. Options: large, medium, icon, 2mp, 4mp, 6mp, 8mp, 10mp, 12mp, 15mp, 20mp, 40mp, 70mp."
        ),
    ] = None,
    number: Annotated[
        ResultCount,
        Field(
            description="Number of results per page (default: 10). Note: More than 10 results may incur additional credits."
        ),
    ] = None,
    page: Annotated[
        PageNumber,
        Field(description="Page number for pagination (default: 1)."),
    ] = None,
    resolve_links: ResolveLinks = False,
) -> str:
    """Search Google Images and get image results.

    Performs a Google Image search and returns structured image results.
    """
    result: str = await serp_google_search(
        query=query,
        search_type="images",
        country=country,
        language=language,
        image_size=image_size,
        number=number,
        page=page,
        resolve_links=resolve_links,
    )
    return result


@mcp.tool(
    title="Search Google News",
    annotations=ToolAnnotations(
        title="Search Google News",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    ),
)
async def serp_google_news(
    query: Annotated[
        SearchQuery,
        Field(description="The search query string for news search. Required."),
    ],
    country: Annotated[
        CountryCode,
        Field(
            description="Country code for localized results (e.g., 'us', 'cn', 'uk'). Default is 'us'."
        ),
    ] = None,
    language: Annotated[
        LanguageCode,
        Field(
            description="Language code for results (e.g., 'en', 'zh-cn', 'fr'). Default is 'en'."
        ),
    ] = None,
    time_range: Annotated[
        Literal["h", "d", "w", "m", "y", "qdr:h", "qdr:d", "qdr:w", "qdr:m", "qdr:y"] | None,
        Field(
            description="Time filter for results. Options: 'h'/'qdr:h' (past hour), 'd'/'qdr:d' (past day), 'w'/'qdr:w' (past week), 'm'/'qdr:m' (past month), 'y'/'qdr:y' (past year), or None for no time restriction (default)."
        ),
    ] = None,
    number: Annotated[
        ResultCount,
        Field(
            description="Number of results per page (default: 10). Note: More than 10 results may incur additional credits."
        ),
    ] = None,
    page: Annotated[
        PageNumber,
        Field(description="Page number for pagination (default: 1)."),
    ] = None,
    resolve_links: ResolveLinks = False,
) -> str:
    """Search Google News and get news article results.

    Performs a Google News search and returns structured news results.
    """
    result: str = await serp_google_search(
        query=query,
        search_type="news",
        country=country,
        language=language,
        time_range=time_range,
        number=number,
        page=page,
        resolve_links=resolve_links,
    )
    return result


@mcp.tool(
    title="Search Google Videos",
    annotations=ToolAnnotations(
        title="Search Google Videos",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    ),
)
async def serp_google_videos(
    query: Annotated[
        SearchQuery,
        Field(description="The search query string for video search. Required."),
    ],
    country: Annotated[
        CountryCode,
        Field(
            description="Country code for localized results (e.g., 'us', 'cn', 'uk'). Default is 'us'."
        ),
    ] = None,
    language: Annotated[
        LanguageCode,
        Field(
            description="Language code for results (e.g., 'en', 'zh-cn', 'fr'). Default is 'en'."
        ),
    ] = None,
    number: Annotated[
        ResultCount,
        Field(
            description="Number of results per page (default: 10). Note: More than 10 results may incur additional credits."
        ),
    ] = None,
    page: Annotated[
        PageNumber,
        Field(description="Page number for pagination (default: 1)."),
    ] = None,
    resolve_links: ResolveLinks = False,
) -> str:
    """Search Google Videos and get video results.

    Performs a Google Video search and returns structured video results.
    """
    result: str = await serp_google_search(
        query=query,
        search_type="videos",
        country=country,
        language=language,
        number=number,
        page=page,
        resolve_links=resolve_links,
    )
    return result


@mcp.tool(
    title="Search Google Places",
    annotations=ToolAnnotations(
        title="Search Google Places",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    ),
)
async def serp_google_places(
    query: Annotated[
        SearchQuery,
        Field(description="The search query string for local places/businesses search. Required."),
    ],
    country: Annotated[
        CountryCode,
        Field(
            description="Country code for localized results (e.g., 'us', 'cn', 'uk'). Default is 'us'."
        ),
    ] = None,
    language: Annotated[
        LanguageCode,
        Field(
            description="Language code for results (e.g., 'en', 'zh-cn', 'fr'). Default is 'en'."
        ),
    ] = None,
    number: Annotated[
        ResultCount,
        Field(
            description="Number of results per page (default: 10). Note: More than 10 results may incur additional credits."
        ),
    ] = None,
    page: Annotated[
        PageNumber,
        Field(description="Page number for pagination (default: 1)."),
    ] = None,
    resolve_links: ResolveLinks = False,
) -> str:
    """Search Google for local places and businesses.

    Performs a Google Places search and returns structured place results.
    """
    result: str = await serp_google_search(
        query=query,
        search_type="places",
        country=country,
        language=language,
        number=number,
        page=page,
        resolve_links=resolve_links,
    )
    return result


@mcp.tool(
    title="Search Google Maps",
    annotations=ToolAnnotations(
        title="Search Google Maps",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    ),
)
async def serp_google_maps(
    query: Annotated[
        SearchQuery,
        Field(description="The search query string for maps/location search. Required."),
    ],
    country: Annotated[
        CountryCode,
        Field(
            description="Country code for localized results (e.g., 'us', 'cn', 'uk'). Default is 'us'."
        ),
    ] = None,
    language: Annotated[
        LanguageCode,
        Field(
            description="Language code for results (e.g., 'en', 'zh-cn', 'fr'). Default is 'en'."
        ),
    ] = None,
    number: Annotated[
        ResultCount,
        Field(
            description="Number of results per page (default: 10). Note: More than 10 results may incur additional credits."
        ),
    ] = None,
    page: Annotated[
        PageNumber,
        Field(description="Page number for pagination (default: 1)."),
    ] = None,
    resolve_links: ResolveLinks = False,
) -> str:
    """Search Google Maps for locations.

    Performs a Google Maps search and returns structured map results.
    """
    result: str = await serp_google_search(
        query=query,
        search_type="maps",
        country=country,
        language=language,
        number=number,
        page=page,
        resolve_links=resolve_links,
    )
    return result
