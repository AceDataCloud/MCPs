"""Validate legacy requests while publishing only current choices in MCP tool schemas."""

from typing import Annotated, Literal, get_args

from pydantic import WithJsonSchema

from core.models import ChatModel, CountTokensModel, MessagesModel

LegacyChatModel = Literal[
    "claude-sonnet-4-5-20250929",
    "claude-opus-4-1-20250805",
    "claude-sonnet-4-20250514",
    "claude-opus-4-20250514",
    "claude-3-7-sonnet-20250219",
    "claude-3-5-sonnet-20241022",
    "claude-3-5-haiku-20241022",
    "claude-3-5-sonnet-20240620",
    "claude-3-haiku-20240307",
    "claude-3-sonnet-20240229",
]

ChatModelInput = Annotated[
    ChatModel | LegacyChatModel,
    WithJsonSchema({"type": "string", "enum": list(get_args(ChatModel))}),
]

MessagesModelInput = Annotated[
    MessagesModel | LegacyChatModel,
    WithJsonSchema({"type": "string", "enum": list(get_args(MessagesModel))}),
]

CountTokensModelInput = Annotated[
    CountTokensModel | LegacyChatModel,
    WithJsonSchema({"type": "string", "enum": list(get_args(CountTokensModel))}),
]
