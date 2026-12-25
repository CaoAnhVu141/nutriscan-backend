import json
from types import SimpleNamespace

import pytest

from app.common.config import settings
from app.modules.recipe.integration.OpenAiRecipeClient import OpenAiRecipeClient
from app.modules.recipe.integration.RecipeGenerationInput import RecipeGenerationInput


@pytest.mark.asyncio
async def test_recipe_request_does_not_send_unsupported_temperature():
    captured = {}

    async def create(**kwargs):
        captured.update(kwargs)
        content = json.dumps({"recipes": [{
            "title": "Cà chua xào", "servings": 2,
            "ingredients": [{"name": "Cà chua", "quantity": 200, "unit": "g"}],
            "steps": [{"stepNumber": 1, "instruction": "Xào cà chua."}],
        }]})
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
        )

    client = OpenAiRecipeClient.__new__(OpenAiRecipeClient)
    client.client = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create))
    )

    result = await client.generateRecipes(RecipeGenerationInput(
        availableIngredients=["Cà chua"]
    ))

    assert captured["model"] == settings.OPENAI_MODEL
    assert captured["response_format"] == {"type": "json_object"}
    assert "temperature" not in captured
    assert result[0].title == "Cà chua xào"
