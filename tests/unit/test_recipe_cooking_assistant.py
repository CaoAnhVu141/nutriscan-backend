import asyncio
import json
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.common.exception.base import BadRequestError
from app.modules.recipe.dto.GeneratedRecipe import StepIngredientUse
from app.modules.recipe.dto.IngredientAvailability import PantryStockItem
from app.modules.recipe.dto.RecipeCookingQuestion import RecipeCookingQuestion
from app.modules.recipe.service.RecipeCookingAssistant import RecipeCookingAssistant


def fixture():
    recipe = SimpleNamespace(
        title="Đậu phụ sốt", description=None, cuisine="Việt", servings=4,
        ingredients=[SimpleNamespace(name="Đậu phụ", quantity=Decimal("400"), unit="g")],
        steps=[SimpleNamespace(stepNumber=2, instruction="Nêm nước tương", durationMinutes=3,
                               completionCue="Sốt sánh", ingredientUses=[StepIngredientUse(name="Đậu phụ", quantity=Decimal("200"), unit="g")])],
    )
    service = SimpleNamespace(
        previewRecipeServings=AsyncMock(return_value=recipe),
        getPantryStock=AsyncMock(return_value=[PantryStockItem(name="Đậu phụ", quantity=Decimal("300"), unit="g")]),
    )
    user = SimpleNamespace(id=7, profile=None, restrictions=[], favoriteCuisines=[])
    return RecipeCookingAssistant(service), service, user


def test_cooking_question_uses_owned_recipe_scaled_servings_and_live_pantry(monkeypatch):
    assistant, service, user = fixture()
    monkeypatch.setattr("app.modules.recipe.service.RecipeCookingAssistant.settings.OPENAI_API_KEY", "test-key")
    create = AsyncMock(return_value=SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"answer":"Dùng ít nước tương hơn."}'))]))
    monkeypatch.setattr("app.modules.recipe.service.RecipeCookingAssistant.AsyncOpenAI", lambda **kwargs: SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))))

    result = asyncio.run(assistant.answer(12, user, RecipeCookingQuestion(stepNumber=2, servings=4, question="Sốt mặn thì sao?")))

    assert result.answer == "Dùng ít nước tương hơn."
    service.previewRecipeServings.assert_awaited_once_with(12, 7, 4)
    service.getPantryStock.assert_awaited_once_with(7)
    messages = create.await_args.kwargs["messages"]
    context = json.loads(messages[1]["content"].split(": ", 1)[1])
    assert context["currentStep"]["number"] == 2
    assert context["recipe"]["servings"] == 4
    assert context["pantry"][0]["quantity"] == "300"


def test_cooking_question_rejects_step_outside_recipe():
    assistant, service, user = fixture()
    with pytest.raises(BadRequestError):
        asyncio.run(assistant.answer(12, user, RecipeCookingQuestion(stepNumber=3, servings=4, question="Hỏi gì?")))
    service.getPantryStock.assert_not_awaited()
