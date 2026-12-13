from pydantic import TypeAdapter

from core.model_inputs import MessagesModelInput


def test_delisted_model_remains_valid_but_is_not_published():
    adapter = TypeAdapter(MessagesModelInput)
    assert "claude-3-haiku-20240307" not in adapter.json_schema()["enum"]
    assert adapter.validate_python("claude-3-haiku-20240307") == "claude-3-haiku-20240307"
