from types import SimpleNamespace

import pytest

from app.modules.pantry.integration.OpenAiVisionClient import OpenAiVisionClient


@pytest.mark.asyncio
async def test_scan_uses_high_detail_and_keeps_valid_ingredients():
    captured = {}

    async def create(**kwargs):
        captured.update(kwargs)
        message = SimpleNamespace(content='{"ingredients": [{"name": "Cà chua", "category": "vegetable", "confidence": 92, "quantity": 3, "unit": "quả"}, {"name": "Rau xanh", "category": "vegetable", "confidence": 55, "quantity": null, "unit": null}]}')
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    vision = OpenAiVisionClient.__new__(OpenAiVisionClient)
    vision.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))

    result = await vision.detectIngredients(b"image bytes", "image/jpeg")

    image = captured["messages"][0]["content"][1]["image_url"]
    assert image["detail"] == "high"
    assert image["url"].startswith("data:image/jpeg;base64,")
    assert [item.name for item in result] == ["Cà chua", "Rau xanh"]
    assert str(result[0].quantity) == "3"
    assert result[0].unit == "quả"
    assert result[1].quantity is None
    assert result[1].unit is None


def test_quantity_and_unit_must_be_a_pair():
    from app.modules.pantry.dto.DetectedIngredient import DetectedIngredient

    item = DetectedIngredient(name="Cà chua", quantity=3, unit=None)
    assert item.quantity is None
    assert item.unit is None
