import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from app.common.exception.base import NotFoundError
from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe, GeneratedRecipeIngredient, GeneratedRecipeStep
from app.modules.recipe.dto.IngredientAvailability import PantryStockItem
from app.modules.recipe.dto.RecipeFeedback import FeedbackMemory, RecipeFeedbackRequest
from app.modules.recipe.enums.RecipeRejectReason import RecipeRejectReason
from app.modules.recipe.integration.RecipeGenerationInput import RecipeGenerationInput
from app.modules.recipe.integration.RecipePromptBuilder import RecipePromptBuilder
from app.modules.recipe.service.RecipeFeedbackService import RecipeFeedbackService
from app.modules.recipe.service.RuleEngine import RuleEngine


def dish(title: str, cuisine: str = "vietnamese", difficulty: str = "easy", ingredient: str = "Đậu phụ") -> GeneratedRecipe:
    return GeneratedRecipe(
        title=title, cuisine=cuisine, difficulty=difficulty,
        ingredients=[GeneratedRecipeIngredient(name=ingredient, quantity="100", unit="g")],
        steps=[GeneratedRecipeStep(stepNumber=1, instruction="Nấu món")],
    )


def test_feedback_changes_ranking_without_overriding_allergy():
    liked = FeedbackMemory(rating="good", title="Đậu phụ kiểu Nhật", cuisine="japanese", difficulty="easy")
    current = RecipeGenerationInput(
        pantryStock=[PantryStockItem(name="Đậu phụ", quantity="300", unit="g")],
        feedbackHistory=[liked],
    )
    vietnamese = dish("Đậu phụ kho", "vietnamese")
    japanese = dish("Đậu phụ áp chảo", "japanese")
    assert RuleEngine.filterRecipes([vietnamese, japanese], current)[0].recipe.title == japanese.title

    disliked = FeedbackMemory(rating="dislike", title="Đậu phụ kho", cuisine="vietnamese", difficulty="easy")
    current.feedbackHistory = [disliked]
    assert RuleEngine.evaluateRecipe(vietnamese, current).matchScore < RuleEngine.evaluateRecipe(japanese, current).matchScore

    current.allergicIngredients = ["Đậu phụ"]
    current.feedbackHistory = [liked]
    assert RuleEngine.evaluateRecipe(japanese, current).rejectReason == RecipeRejectReason.ALLERGEN


def test_difficult_feedback_penalizes_complex_recipes_and_prompt_contains_history():
    difficult = FeedbackMemory(rating="difficult", reason="time", title="Món lâu", cuisine="vietnamese", difficulty="medium", minutes=20)
    easy = dish("Món dễ")
    hard = dish("Món khó", difficulty="hard")
    hard.cookMinutes = 35
    current = RecipeGenerationInput(feedbackHistory=[difficult])
    assert RuleEngine.feedbackPreferenceScore(hard, current.feedbackHistory) < RuleEngine.feedbackPreferenceScore(easy, current.feedbackHistory)
    prompt = RecipePromptBuilder.buildUserPrompt(current)
    assert '"rating": "difficult"' in prompt
    assert '"minutes": 20' in prompt


def test_feedback_is_upserted_only_for_owned_recipe():
    recipe = SimpleNamespace(id=5)
    recipe_repo = SimpleNamespace(findByIdAndUserId=AsyncMock(return_value=recipe))
    feedback_repo = SimpleNamespace(
        findByRecipeAndUser=AsyncMock(return_value=None),
        save=AsyncMock(side_effect=lambda item: item),
    )
    service = RecipeFeedbackService(recipe_repo, feedback_repo)
    created = asyncio.run(service.upsert(5, 7, RecipeFeedbackRequest(rating="good", reason="taste", note="  Vừa miệng  ")))
    assert created.userId == 7 and created.recipeId == 5
    assert created.note == "Vừa miệng"

    feedback_repo.findByRecipeAndUser.return_value = created
    changed = asyncio.run(service.upsert(5, 7, RecipeFeedbackRequest(rating="difficult", reason="time")))
    assert changed is created
    assert changed.rating == "difficult"
    assert changed.note is None

    recipe_repo.findByIdAndUserId.return_value = None
    with pytest.raises(NotFoundError):
        asyncio.run(service.get(5, 8))
    recipe_repo.findByIdAndUserId.assert_awaited_with(5, 8)


def test_invalid_reason_for_rating_is_rejected():
    with pytest.raises(ValidationError):
        RecipeFeedbackRequest(rating="good", reason="too_spicy")
