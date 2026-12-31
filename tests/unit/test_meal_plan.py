from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace

import app.common.EntityRegistry  # noqa: F401
from app.modules.mealplan.service.MealPlanService import allocate_recipe, eligible
from app.modules.mealplan.dto.MealPlanSchemas import MealPlanCreateRequest
from app.modules.recipe.dto.IngredientAvailability import PantryStockItem
from app.modules.recipe.entity.Recipe import Recipe
from app.modules.recipe.entity.RecipeIngredient import RecipeIngredient
from app.modules.recipe.entity.RecipeStep import RecipeStep
from app.modules.user.enums.DietStyle import DietStyle
from app.modules.user.enums.RestrictionType import RestrictionType


def recipe(name="Rau xào", quantity="100", unit="g"):
    item = Recipe(id=1, userId=1, title=name, servings=2, prepMinutes=10, cookMinutes=10, estimatedCost=Decimal("40000"))
    item.ingredients = [RecipeIngredient(name="Cà rốt", quantity=Decimal(quantity), unit=unit)]
    item.steps = [RecipeStep(stepNumber=1, instruction="Nấu chín")]
    return item


def test_plan_does_not_reuse_the_same_pantry_quantity():
    today = date.today()
    stock = [PantryStockItem(id=11, name="Cà rốt", quantity=Decimal("150"), unit="g", expiryDate=today + timedelta(days=4))]
    remaining = {11: Decimal("150")}
    first, _ = allocate_recipe(recipe(), today, 2, stock, remaining)
    second, _ = allocate_recipe(recipe(), today + timedelta(days=1), 2, stock, remaining)
    assert first[0].status == "enough"
    assert second[0].status == "insufficient"
    assert second[0].missingQuantity == Decimal("50")
    assert stock[0].quantity == Decimal("150")


def test_future_meal_cannot_use_expired_lot():
    today = date.today()
    stock = [PantryStockItem(id=11, name="Cà rốt", quantity=Decimal("200"), unit="g", expiryDate=today)]
    result, _ = allocate_recipe(recipe(), today + timedelta(days=1), 2, stock, {11: Decimal("200")})
    assert result[0].status == "insufficient"
    assert result[0].missingQuantity == Decimal("100")


def test_profile_allergy_and_budget_exclude_recipe():
    today = date.today()
    request = MealPlanCreateRequest(startDate=today, days=3, budgetPerMeal=Decimal("15000"))
    user = SimpleNamespace(profile=SimpleNamespace(dietStyle=DietStyle.NORMAL), restrictions=[], favoriteCuisines=[])
    assert not eligible(recipe(), user, request)
    request.budgetPerMeal = Decimal("30000")
    assert eligible(recipe(), user, request)
    user.restrictions = [SimpleNamespace(ingredientName="Cà rốt", restrictionType=RestrictionType.ALLERGIC)]
    assert not eligible(recipe(), user, request)


def test_regenerate_changes_unlocked_meal_when_alternative_exists():
    from app.modules.mealplan.service.MealPlanService import MealPlanService

    first = recipe("Rau xào")
    second = recipe("Rau luộc")
    second.id = 2
    request = MealPlanCreateRequest(startDate=date.today(), days=3)
    user = SimpleNamespace(profile=None, restrictions=[], favoriteCuisines=[])
    slots = [{"date": date.today().isoformat(), "mealType": "lunch", "recipeId": 1, "locked": False}]
    MealPlanService.fill(slots, request, user, [first, second], [], avoidCurrent=True)
    assert slots[0]["recipeId"] == 2
