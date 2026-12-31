from decimal import ROUND_HALF_UP, Decimal
from typing import Annotated

from fastapi import Depends

from app.modules.nutrition.dto.NutritionFacts import RecipeNutrition
from app.modules.nutrition.integration.LocalNutritionTable import (
    LocalNutritionTableDep,
)
from app.modules.nutrition.service.UnitConverter import UnitConverter
from app.modules.recipe.entity.Recipe import Recipe

HUNDRED_GRAM = Decimal("100")
PERCENT = Decimal("100")


class NutritionService:

    def __init__(self, nutritionTable: LocalNutritionTableDep) -> None:
        self.nutritionTable = nutritionTable

    @staticmethod
    def round2(value: Decimal) -> Decimal:
        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def calculateForRecipe(self, recipe: Recipe) -> RecipeNutrition:

        totalCalories = Decimal("0")
        totalProtein = Decimal("0")
        totalCarbs = Decimal("0")
        totalFat = Decimal("0")

        countedItems = 0
        skipped: list[str] = []

        for item in recipe.ingredients:

            facts = self.nutritionTable.lookup(item.name)
            if facts is None:
                skipped.append(item.name)
                continue

            grams = UnitConverter.toGram(item.quantity, item.unit, item.name)
            if grams is None:
                skipped.append(item.name)
                continue

            ratio = grams / HUNDRED_GRAM

            totalCalories += facts.caloriesKcal * ratio
            totalProtein += facts.proteinG * ratio
            totalCarbs += facts.carbsG * ratio
            totalFat += facts.fatG * ratio
            countedItems += 1

        servings = Decimal(recipe.servings or 1)
        totalItems = len(recipe.ingredients) or 1

        coverage = int(
            (Decimal(countedItems) / Decimal(totalItems) * PERCENT).to_integral_value()
        )

        return RecipeNutrition(
            caloriesPerServing=self.round2(totalCalories / servings),
            proteinG=self.round2(totalProtein / servings),
            carbsG=self.round2(totalCarbs / servings),
            fatG=self.round2(totalFat / servings),
            coveragePercent=coverage,
            skippedIngredients=skipped,
        )

    def applyToRecipe(self, recipe: Recipe) -> RecipeNutrition:
        nutrition = self.calculateForRecipe(recipe)

        # Không lưu 0 như một kết quả dinh dưỡng khi chưa tra được nguyên liệu nào.
        has_estimate = nutrition.coveragePercent > 0
        recipe.caloriesPerServing = nutrition.caloriesPerServing if has_estimate else None
        recipe.proteinG = nutrition.proteinG if has_estimate else None
        recipe.carbsG = nutrition.carbsG if has_estimate else None
        recipe.fatG = nutrition.fatG if has_estimate else None

        return nutrition


NutritionServiceDep = Annotated[NutritionService, Depends(NutritionService)]
