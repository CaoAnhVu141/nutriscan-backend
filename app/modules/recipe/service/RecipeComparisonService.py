from datetime import date, timedelta
from decimal import Decimal
from typing import Annotated
from fastapi import Depends

from app.common.exception.base import NotFoundError
from app.modules.pantry.repository.IngredientRepository import IngredientRepositoryDep
from app.modules.recipe.dto.RecipeComparison import RecipeComparisonItem, RecipeComparisonRequest, RecipeComparisonResponse
from app.modules.recipe.repository.RecipeRepository import RecipeRepositoryDep
from app.modules.recipe.service.RuleEngine import normalize_stock_name, unit_spec

class RecipeComparisonService:
    def __init__(self, recipes: RecipeRepositoryDep, ingredients: IngredientRepositoryDep) -> None:
        self.recipes = recipes
        self.ingredients = ingredients

    async def compare(self, userId: int, request: RecipeComparisonRequest) -> RecipeComparisonResponse:
        entities = []
        for recipeId in request.recipeIds:
            recipe = await self.recipes.findByIdAndUserId(recipeId, userId)
            if recipe is None:
                raise NotFoundError("Không tìm thấy một công thức đã chọn")
            entities.append(recipe)
        stock = await self.ingredients.findAllByUserId(userId=userId, offset=0, limit=500)
        today = date.today()
        stock = [item for item in stock if item.quantity > 0 and item.expiryDate >= today]
        items = []
        for recipe in entities:
            availableCount = 0
            missingCount = 0
            expiringCount = 0
            for ingredient in recipe.ingredients:
                matching = [item for item in stock if normalize_stock_name(item.name) == normalize_stock_name(ingredient.name)]
                if not matching or ingredient.quantity is None or not ingredient.unit:
                    missingCount += 1
                    continue
                kind, factor = unit_spec(ingredient.unit)
                available = sum((item.quantity * unit_spec(item.unit)[1] / factor for item in matching if unit_spec(item.unit)[0] == kind), Decimal("0"))
                if available >= ingredient.quantity:
                    availableCount += 1
                    if any(item.expiryDate <= today + timedelta(days=3) for item in matching):
                        expiringCount += 1
                else:
                    missingCount += 1
            items.append(RecipeComparisonItem(recipeId=recipe.id, title=recipe.title, minutes=(recipe.prepMinutes or 0) + (recipe.cookMinutes or 0) or None, estimatedCost=recipe.estimatedCost, availableCount=availableCount, totalIngredientCount=len(recipe.ingredients), missingCount=missingCount, expiringCount=expiringCount, caloriesPerServing=recipe.caloriesPerServing, proteinG=recipe.proteinG))
        first, second = items
        faster = first if (first.minutes or 9999) <= (second.minutes or 9999) else second
        cheaper = first if first.estimatedCost is not None and (second.estimatedCost is None or first.estimatedCost <= second.estimatedCost) else second
        expiring = first if first.expiringCount >= second.expiringCount else second
        conclusion = f"{faster.title} nhanh hơn; {cheaper.title} tiết kiệm hơn; {expiring.title} tận dụng được nhiều nguyên liệu sắp hết hạn hơn."
        return RecipeComparisonResponse(items=items, conclusion=conclusion)

RecipeComparisonServiceDep = Annotated[RecipeComparisonService, Depends(RecipeComparisonService)]
