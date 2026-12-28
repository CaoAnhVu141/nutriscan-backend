import asyncio
from datetime import date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.common.exception.base import BadRequestError
from app.modules.recipe.service.RecipeService import RecipeService


def saved_recipe(recipe_id: int):
    ingredient = SimpleNamespace(
        id=recipe_id,
        name="Cà rốt",
        quantity=Decimal("300"),
        unit="g",
        isAvailable=False,
        note=None,
    )
    recipe = SimpleNamespace(
        id=recipe_id,
        userId=1,
        title="Canh cà rốt",
        description=None,
        cuisine=None,
        difficulty="medium",
        servings=2,
        prepMinutes=None,
        cookMinutes=None,
        estimatedCost=None,
        caloriesPerServing=None,
        proteinG=None,
        carbsG=None,
        fatG=None,
        source="ai_generated",
        isFavorite=False,
        createdAt=datetime.now(),
        updatedAt=datetime.now(),
        ingredients=[ingredient],
        steps=[],
    )
    return recipe, ingredient


class FakeIngredientRepository:
    def __init__(self):
        self.quantity = Decimal("200")
        self.calls = 0

    async def findAllByUserId(self, *, userId, offset, limit):
        self.calls += 1
        return [
            SimpleNamespace(
                name="Cà rốt", quantity=self.quantity, unit="g",
                expiryDate=date.today() + timedelta(days=1),
            ),
            SimpleNamespace(
                name="Cà rốt", quantity=Decimal("1000"), unit="g",
                expiryDate=date.today() - timedelta(days=1),
            ),
        ]


class FakeRecipeRepository:
    def __init__(self, recipes):
        self.recipes = recipes

    async def findAllByUserId(self, *, userId, offset, limit, favoriteOnly):
        return self.recipes

    async def findByIdAndUserId(self, *, recipeId, userId):
        return next((recipe for recipe in self.recipes if recipe.id == recipeId), None)


def test_saved_recipe_rechecks_current_pantry_without_mutating_recipe():
    recipe, ingredient = saved_recipe(1)
    pantry = FakeIngredientRepository()
    service = RecipeService(
        FakeRecipeRepository([recipe]), pantry, None, None, None
    )

    first = asyncio.run(service.getRecipeResponseById(1, 1))
    assert first.canCook is False
    assert first.ingredientAvailability[0].status == "insufficient"
    assert first.ingredientAvailability[0].missingQuantity == Decimal("100")
    assert ingredient.isAvailable is False

    pantry.quantity = Decimal("400")
    second = asyncio.run(service.getRecipeResponseById(1, 1))
    assert second.canCook is True
    assert second.ingredients[0].isAvailable is True
    assert ingredient.isAvailable is False


def test_list_fetches_pantry_once_for_multiple_recipes():
    recipes = [saved_recipe(1)[0], saved_recipe(2)[0]]
    pantry = FakeIngredientRepository()
    service = RecipeService(
        FakeRecipeRepository(recipes), pantry, None, None, None
    )

    responses = asyncio.run(service.getAllRecipeResponses(1))

    assert len(responses) == 2
    assert pantry.calls == 1
    assert all(item.ingredientAvailability[0].missingQuantity == Decimal("100") for item in responses)


def test_servings_preview_scales_ingredients_and_rechecks_stock_without_saving():
    recipe, ingredient = saved_recipe(1)
    recipe.estimatedCost = Decimal("20000")
    pantry = FakeIngredientRepository()
    service = RecipeService(FakeRecipeRepository([recipe]), pantry, None, None, None)

    one_portion = asyncio.run(service.previewRecipeServings(1, 1, 1))
    three_portions = asyncio.run(service.previewRecipeServings(1, 1, 3))

    assert one_portion.servings == 1
    assert one_portion.ingredients[0].quantity == Decimal("150.000")
    assert one_portion.canCook is True
    assert one_portion.estimatedCost == Decimal("10000.00")
    assert three_portions.servings == 3
    assert three_portions.ingredients[0].quantity == Decimal("450.000")
    assert three_portions.ingredientAvailability[0].missingQuantity == Decimal("250")
    assert recipe.servings == 2
    assert ingredient.quantity == Decimal("300")
    assert recipe.estimatedCost == Decimal("20000")


def test_servings_preview_rounds_up_small_quantities():
    recipe, ingredient = saved_recipe(1)
    ingredient.quantity = Decimal("0.001")
    preview = RecipeService.toScaledRecipeResponse(recipe, [], 1)
    assert preview.ingredients[0].quantity == Decimal("0.001")
    assert ingredient.quantity == Decimal("0.001")


def test_servings_preview_rejects_out_of_range_value():
    recipe, _ = saved_recipe(1)
    with pytest.raises(BadRequestError):
        RecipeService.toScaledRecipeResponse(recipe, [], 0)
