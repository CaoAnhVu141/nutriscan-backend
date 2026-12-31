import asyncio
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.common.exception.base import NotFoundError
from app.modules.nutrition.dto.MealLogCreateRequest import MealLogCreateRequest
from app.modules.nutrition.integration.LocalNutritionTable import LocalNutritionTable
from app.modules.nutrition.service.MealLogService import MealLogService
from app.modules.nutrition.service.NutritionService import NutritionService
from app.modules.nutrition.service.UnitConverter import UnitConverter


def build_service(ingredients):
    recipe = SimpleNamespace(id=5, title="Món thử", servings=2, ingredients=ingredients)
    recipes = SimpleNamespace(findByIdAndUserId=AsyncMock(return_value=recipe))
    logs = SimpleNamespace(save=AsyncMock(side_effect=lambda item: item))
    return MealLogService(logs, recipes, NutritionService(LocalNutritionTable())), recipe, logs, recipes


def ingredient(name, quantity, unit):
    return SimpleNamespace(name=name, quantity=quantity, unit=unit)


def test_partial_estimate_and_user_edit_are_saved_as_total_eaten():
    service, _, logs, recipes = build_service([
        ingredient("Đậu hũ", Decimal("200"), "g"),
        ingredient("Nguyên liệu chưa biết", Decimal("50"), "g"),
    ])
    preview = asyncio.run(service.previewRecipeNutrition(5, 9, Decimal("1.5")))
    assert preview.coveragePercent == 50
    assert preview.skippedIngredients == ["Nguyên liệu chưa biết"]
    assert preview.caloriesKcal == Decimal("114.00")
    recipes.findByIdAndUserId.assert_awaited_once_with(recipeId=5, userId=9)

    user = SimpleNamespace(id=9)
    request = MealLogCreateRequest(recipeId=5, servings=Decimal("1.5"), caloriesKcal=Decimal("120"), proteinG=None)
    saved = asyncio.run(service.createMealLog(user, request))
    assert saved.caloriesKcal == Decimal("120")
    assert saved.proteinG is None  # Người dùng cố ý để trống, không lấy lại ước tính.
    assert saved.carbsG == preview.carbsG
    logs.save.assert_awaited_once()


def test_unmatched_ingredients_do_not_create_fake_zero_calories():
    service, recipe, _, _ = build_service([ingredient("Không có trong bảng", Decimal("100"), "g")])
    preview = asyncio.run(service.previewRecipeNutrition(5, 9, Decimal("1")))
    assert preview.coveragePercent == 0
    assert preview.caloriesKcal is None
    assert preview.proteinG is None
    NutritionService(LocalNutritionTable()).applyToRecipe(recipe)
    assert recipe.caloriesPerServing is None
    assert UnitConverter.toGram(None, None, "Đậu hũ") is None
    assert LocalNutritionTable.lookup("cá") is None
    assert LocalNutritionTable.lookup("bò") is None
    assert LocalNutritionTable.lookup("Thịt bò thăn") is not None


def test_preview_only_accesses_the_users_own_recipe():
    service, _, _, recipes = build_service([])
    recipes.findByIdAndUserId.return_value = None
    with pytest.raises(NotFoundError):
        asyncio.run(service.previewRecipeNutrition(5, 9, Decimal("1")))
