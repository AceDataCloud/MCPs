from pydantic import TypeAdapter

from core.model_inputs import ImageModelInput


def test_delisted_model_remains_valid_but_is_not_published():
    adapter = TypeAdapter(ImageModelInput)
    assert "gpt-image-1" not in adapter.json_schema()["enum"]
    assert adapter.validate_python("gpt-image-1") == "gpt-image-1"
