import asyncio
from datetime import date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.common.exception.base import BadRequestError, ConflictError
from app.modules.recipe.dto.RecipeCook import RecipeCookRequest
from app.modules.recipe.service.RecipeConsumptionPlanner import plan_recipe_consumption
from app.modules.recipe.service.RecipeService import RecipeService


def batch(batch_id: int, quantity: str, unit: str = "g", days: int = 1):
    return SimpleNamespace(
        id=batch_id, name="Cà rốt", quantity=Decimal(quantity), unit=unit,
        expiryDate=date.today() + timedelta(days=days),
    )


def recipe(*ingredient_ids: int):
    ingredients = [SimpleNamespace(
        id=item_id, name="Cà rốt", quantity=Decimal("100"),
        unit="g", isAvailable=True, note=None,
    ) for item_id in ingredient_ids]
    return SimpleNamespace(
        id=10, userId=1, title="Canh cà rốt", description=None,
        cuisine=None, difficulty="medium", servings=2,
        prepMinutes=None, cookMinutes=None, estimatedCost=None,
        caloriesPerServing=None, proteinG=None, carbsG=None, fatG=None,
        source="ai_generated", isFavorite=False,
        createdAt=datetime.now(), updatedAt=datetime.now(),
        ingredients=ingredients, steps=[],
    )


def request(*items: tuple[int, str, str]):
    return RecipeCookRequest(ingredients=[
        {"recipeIngredientId": item_id, "quantity": quantity, "unit": unit}
        for item_id, quantity, unit in items
    ])


def test_preview_uses_earliest_unexpired_batches_and_converts_units():
    plan = plan_recipe_consumption(
        recipe(1), request((1, "250", "g")),
        [batch(3, "200", days=3), batch(2, "0.1", unit="kg", days=1),
         batch(1, "500", days=-1)],
    )

    assert plan.canCook is True
    assert [(item.pantryIngredientId, item.quantity, item.unit)
            for item in plan.items[0].deductions] == [
        (2, Decimal("0.100"), "kg"),
        (3, Decimal("150.000"), "g"),
    ]
    assert plan.items[0].missingQuantity == 0


def test_duplicate_recipe_ingredients_cannot_spend_same_stock_twice():
    plan = plan_recipe_consumption(
        recipe(1, 2), request((1, "100", "g"), (2, "100", "g")),
        [batch(1, "150")],
    )
    assert plan.canCook is False
    assert plan.items[1].missingQuantity == Decimal("50")


def test_rejects_ingredient_not_in_recipe():
    with pytest.raises(BadRequestError):
        plan_recipe_consumption(recipe(1), request((99, "10", "g")), [batch(1, "100")])


def test_unknown_unit_does_not_match_mass_conversion_group():
    plan = plan_recipe_consumption(
        recipe(1), request((1, "1", "mass")), [batch(1, "1", unit="kg")]
    )
    assert plan.canCook is False
    assert plan.items[0].missingQuantity == Decimal("1")


class FakeRecipeRepository:
    async def findByIdAndUserId(self, *, recipeId, userId):
        return recipe(1)


class FakeIngredientRepository:
    def __init__(self, stock):
        self.stock = stock
        self.locked = False
        self.deleted = []
        self.updated = []

    async def findConsumableByUserId(self, userId, *, forUpdate=False):
        self.locked = forUpdate
        return list(self.stock)

    async def findAllByUserId(self, *, userId, offset, limit):
        return list(self.stock)

    async def update(self, item):
        self.updated.append(item.id)

    async def delete(self, item):
        self.deleted.append(item.id)
        self.stock.remove(item)


def test_cook_depletes_batch_and_returns_current_recipe_status():
    repository = FakeIngredientRepository([batch(1, "100"), batch(2, "50")])
    service = RecipeService(FakeRecipeRepository(), repository, None, None, None)

    result = asyncio.run(service.cookRecipe(10, 1, request((1, "120", "g"))))

    assert repository.locked is True
    assert repository.deleted == [1]
    assert repository.updated == [2]
    assert repository.stock[0].quantity == Decimal("30.000")
    assert result.recipe.canCook is False
    assert result.recipe.ingredientAvailability[0].missingQuantity == Decimal("70")


def test_cook_rejects_shortage_without_changing_stock():
    repository = FakeIngredientRepository([batch(1, "50")])
    service = RecipeService(FakeRecipeRepository(), repository, None, None, None)

    with pytest.raises(ConflictError):
        asyncio.run(service.cookRecipe(10, 1, request((1, "100", "g"))))

    assert repository.stock[0].quantity == Decimal("50")
    assert repository.deleted == []
    assert repository.updated == []


def test_cook_rechecks_stock_after_a_successful_preview():
    repository = FakeIngredientRepository([batch(1, "100")])
    service = RecipeService(FakeRecipeRepository(), repository, None, None, None)
    planned = asyncio.run(service.previewCookRecipe(10, 1, request((1, "100", "g"))))
    assert planned.canCook is True
    repository.stock[0].quantity = Decimal("40")

    with pytest.raises(ConflictError):
        asyncio.run(service.cookRecipe(10, 1, request((1, "100", "g"))))

    assert repository.stock[0].quantity == Decimal("40")
    assert repository.deleted == []
    assert repository.updated == []


def test_cook_uses_quantity_from_adjusted_servings():
    repository = FakeIngredientRepository([batch(1, "150")])
    service = RecipeService(FakeRecipeRepository(), repository, None, None, None)
    scaled = asyncio.run(service.previewRecipeServings(10, 1, 3))

    assert scaled.ingredients[0].quantity == Decimal("150.000")
    result = asyncio.run(service.cookRecipe(
        10, 1, request((1, str(scaled.ingredients[0].quantity), "g"))
    ))

    assert repository.deleted == [1]
    assert result.recipe.canCook is False
