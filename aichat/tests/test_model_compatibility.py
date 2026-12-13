from pydantic import TypeAdapter

from core.model_inputs import AiChatV2ModelInput


def test_delisted_model_remains_valid_but_is_not_published():
    adapter = TypeAdapter(AiChatV2ModelInput)
    assert "gemini-2.5-pro" not in adapter.json_schema()["enum"]
    assert adapter.validate_python("gemini-2.5-pro") == "gemini-2.5-pro"
