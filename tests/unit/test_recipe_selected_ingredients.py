from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.common.exception.base import BadRequestError
from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe, GeneratedRecipeIngredient, GeneratedRecipeStep
from app.modules.recipe.dto.RecipeGenerateRequest import RecipeGenerateRequest
from app.modules.recipe.enums.RecipeRejectReason import RecipeRejectReason
from app.modules.recipe.integration.RecipePromptBuilder import RecipePromptBuilder
from app.modules.recipe.service.RecipeService import RecipeService
from app.modules.recipe.service.RuleEngine import RuleEngine
from app.modules.user.enums.DietStyle import DietStyle
from app.modules.user.enums.RestrictionType import RestrictionType


class FakeIngredientRepository:
    def __init__(self, items):
        self.items = items

    async def findAllByUserId(self, userId, offset, limit):
        return self.items[offset:offset + limit]


class FakeKitchenToolRepository:
    async def findAllByUserId(self, userId, offset, limit):
        return []


def pantry_item(item_id, name, quantity, expires_in=5):
    return SimpleNamespace(
        id=item_id, name=name, quantity=Decimal(quantity), unit="g",
        expiryDate=date.today() + timedelta(days=expires_in),
    )


def service(items):
    return RecipeService(None, FakeIngredientRepository(items), FakeKitchenToolRepository(), None, None)


USER = SimpleNamespace(id=7, profile=None, restrictions=[], favoriteCuisines=[])


@pytest.mark.asyncio
async def test_selected_batches_only_are_sent_to_ai_and_used_for_quantity():
    current = service([
        pantry_item(1, "Cà chua", "100"),
        pantry_item(2, "Cà chua", "200"),
        pantry_item(3, "Thịt bò", "500"),
    ])
    generation_input = await current.buildGenerationInput(
        USER, RecipeGenerateRequest(selectedIngredientIds=[1, 2]),
    )

    assert [item.id for item in generation_input.pantryStock] == [1, 2]
    assert generation_input.excludedIngredients == ["Thịt bò"]
    prompt = RecipePromptBuilder.buildUserPrompt(generation_input)
    assert "Thịt bò" in prompt.split("Nguyên liệu người dùng BỎ CHỌN")[1]
    assert "Cà chua: 100 g" in prompt and "Cà chua: 200 g" in prompt

    recipe = GeneratedRecipe(
        title="Bò xào", ingredients=[GeneratedRecipeIngredient(name="Thịt bò", quantity="100", unit="g")],
        steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào")],
    )
    result = RuleEngine.evaluateRecipe(recipe, generation_input)
    assert result.isRejected
    assert result.rejectReason == RecipeRejectReason.UNSELECTED_INGREDIENT

    shorter_name = GeneratedRecipe(
        title="Bò xào", ingredients=[GeneratedRecipeIngredient(name="Bò", quantity="100", unit="g")],
        steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào")],
    )
    assert RuleEngine.evaluateRecipe(shorter_name, generation_input).isRejected

    one_batch = await current.buildGenerationInput(
        USER, RecipeGenerateRequest(selectedIngredientIds=[1]),
    )
    assert [item.id for item in one_batch.pantryStock] == [1]
    assert "Cà chua" not in one_batch.excludedIngredients
    tomato_recipe = GeneratedRecipe(
        title="Cà chua xào", ingredients=[GeneratedRecipeIngredient(name="Cà chua", quantity="150", unit="g")],
        steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào")],
    )
    checked = RuleEngine.evaluateRecipe(tomato_recipe, one_batch)
    assert checked.ingredientAvailability[0].availableQuantity == Decimal("100")
    assert checked.ingredientAvailability[0].missingQuantity == Decimal("50")


@pytest.mark.asyncio
async def test_selected_batch_must_be_owned_and_unexpired():
    current = service([pantry_item(1, "Cà chua", "100"), pantry_item(2, "Cà rốt", "100", expires_in=-1)])

    for invalid_ids in ([999], [2], [1, 999]):
        with pytest.raises(BadRequestError):
            await current.buildGenerationInput(USER, RecipeGenerateRequest(selectedIngredientIds=invalid_ids))


@pytest.mark.asyncio
async def test_empty_selection_is_rejected_but_legacy_request_uses_full_pantry():
    current = service([pantry_item(1, "Cà chua", "100")])
    with pytest.raises(BadRequestError):
        await current.buildGenerationInput(USER, RecipeGenerateRequest(selectedIngredientIds=[]))

    legacy = await current.buildGenerationInput(USER, RecipeGenerateRequest())
    assert [item.id for item in legacy.pantryStock] == [1]


@pytest.mark.asyncio
async def test_generation_input_reads_diet_allergies_and_favorite_cuisine_from_user():
    current = service([pantry_item(1, "Đậu phụ", "200")])
    user = SimpleNamespace(
        id=7,
        profile=SimpleNamespace(spiceLevel=None, dietStyle=DietStyle.VEGETARIAN, budgetPerMeal=None),
        restrictions=[SimpleNamespace(ingredientName="Đậu phộng", restrictionType=RestrictionType.ALLERGIC)],
        favoriteCuisines=[SimpleNamespace(cuisineName="Nhật Bản")],
    )

    result = await current.buildGenerationInput(user, RecipeGenerateRequest(selectedIngredientIds=[1]))

    assert result.dietStyle == DietStyle.VEGETARIAN
    assert result.allergicIngredients == ["Đậu phộng"]
    assert result.favoriteCuisines == ["Nhật Bản"]
