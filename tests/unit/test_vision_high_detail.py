from types import SimpleNamespace

import pytest

from app.modules.pantry.integration.OpenAiVisionClient import OpenAiVisionClient


@pytest.mark.asyncio
async def test_scan_uses_high_detail_and_keeps_valid_ingredients():
    captured = {}

    async def create(**kwargs):
        captured.update(kwargs)
        message = SimpleNamespace(content='{"ingredients": [{"name": "Cà chua", "category": "vegetable", "confidence": 92}]}')
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    vision = OpenAiVisionClient.__new__(OpenAiVisionClient)
    vision.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))

    result = await vision.detectIngredients(b"image bytes", "image/jpeg")

    image = captured["messages"][0]["content"][1]["image_url"]
    assert image["detail"] == "high"
    assert image["url"].startswith("data:image/jpeg;base64,")
    assert [item.name for item in result] == ["Cà chua"]
