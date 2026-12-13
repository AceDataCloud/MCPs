"""Validate legacy requests while publishing only current choices in MCP tool schemas."""

from typing import Annotated, Literal, get_args

from pydantic import WithJsonSchema

from core.types import ChatModel, ImageModel, ResponsesModel

LegacyChatModel = Literal[
    "gpt-5:free",
    "gpt-5",
    "gpt-5-pro",
    "gpt-5-mini",
    "gpt-5-nano",
    "gpt-4",
    "gpt-4.1-nano",
    "gpt-35-turbo-16k",
    "o1",
    "o1-mini",
    "o1-pro",
    "o3",
    "o3-mini",
    "o3-pro",
    "o4-mini",
]

ChatModelInput = Annotated[
    ChatModel | LegacyChatModel,
    WithJsonSchema({"type": "string", "enum": list(get_args(ChatModel))}),
]

LegacyResponsesModel = Literal[
    "gpt-5",
    "gpt-5-pro",
    "gpt-5-mini",
    "gpt-5-nano",
    "gpt-4",
    "gpt-4-all",
    "gpt-4-turbo",
    "gpt-4-turbo-preview",
    "gpt-4-vision-preview",
    "gpt-4.1-nano",
    "gpt-4.1-nano-2025-04-14",
    "gpt-4.5-preview",
    "gpt-4.5-preview-2025-02-27",
    "gpt-4o-mini-search-preview",
    "gpt-4o-mini-search-preview-2025-03-11",
    "gpt-4o-search-preview",
    "gpt-4o-search-preview-2025-03-11",
    "gpt-35-turbo-16k",
    "o1",
    "o1-2024-12-17",
    "o1-all",
    "o1-mini",
    "o1-mini-2024-09-12",
    "o1-mini-all",
    "o1-preview",
    "o1-preview-2024-09-12",
    "o1-preview-all",
    "o1-pro",
    "o1-pro-2025-03-19",
    "o1-pro-all",
    "o3",
    "o3-2025-04-16",
    "o3-all",
    "o3-mini",
    "o3-mini-2025-01-31",
    "o3-mini-2025-01-31-high",
    "o3-mini-2025-01-31-low",
    "o3-mini-2025-01-31-medium",
    "o3-mini-all",
    "o3-mini-high",
    "o3-mini-high-all",
    "o3-mini-low",
    "o3-mini-medium",
    "o3-pro",
    "o3-pro-2025-06-10",
    "o4-mini",
    "o4-mini-2025-04-16",
    "o4-mini-all",
    "o4-mini-high-all",
]

ResponsesModelInput = Annotated[
    ResponsesModel | LegacyResponsesModel,
    WithJsonSchema({"type": "string", "enum": list(get_args(ResponsesModel))}),
]

LegacyImageModel = Literal[
    "dall-e-2",
    "dall-e-3",
    "gpt-image-1",
    "gpt-image-1.5",
]

ImageModelInput = Annotated[
    ImageModel | LegacyImageModel,
    WithJsonSchema({"type": "string", "enum": list(get_args(ImageModel))}),
]
