from datetime import date
from decimal import Decimal
from typing import Annotated
from fastapi import Depends

from app.common.exception.base import BadRequestError, NotFoundError
from app.modules.pantry.repository.IngredientRepository import IngredientRepositoryDep
from app.modules.recipe.dto.RecipeShoppingList import RecipeShoppingListRequest, RecipeShoppingListResponse, RecipeShoppingNeed
from app.modules.recipe.repository.RecipeRepository import RecipeRepositoryDep
from app.modules.recipe.service.RuleEngine import normalize_stock_name, unit_spec

class RecipeShoppingListService:
    def __init__(self, recipes: RecipeRepositoryDep, ingredients: IngredientRepositoryDep) -> None:
        self.recipes = recipes
        self.ingredients = ingredients

    async def build(self, userId: int, request: RecipeShoppingListRequest) -> RecipeShoppingListResponse:
        recipes = []
        for recipeId in dict.fromkeys(request.recipeIds):
            recipe = await self.recipes.findByIdAndUserId(recipeId, userId)
            if recipe is None:
                raise NotFoundError("Không tìm thấy một công thức đã chọn")
            recipes.append(recipe)
        stock = await self.ingredients.findAllByUserId(userId=userId, offset=0, limit=500)
        today = date.today()
        available = [item for item in stock if item.quantity > 0 and item.expiryDate >= today]
        required: dict[tuple[str, str], dict] = {}
        for recipe in recipes:
            for item in recipe.ingredients:
                if item.quantity is None or not item.unit:
                    key = (normalize_stock_name(item.name), item.unit or "")
                    required.setdefault(key, {"name": item.name, "unit": item.unit, "quantity": None, "titles": set()})["quantity"] = None
                    continue
                kind, factor = unit_spec(item.unit)
                key = (normalize_stock_name(item.name), kind)
                entry = required.setdefault(key, {"name": item.name, "unit": item.unit, "kind": kind, "factor": factor, "quantity": Decimal("0"), "titles": set()})
                entry["quantity"] += item.quantity * factor
                entry["titles"].add(recipe.title)
        items: list[RecipeShoppingNeed] = []
        for entry in required.values():
            if entry["quantity"] is None:
                items.append(RecipeShoppingNeed(name=entry["name"], quantity=None, unit=entry["unit"], recipeTitles=sorted(entry["titles"])))
                continue
            _, requiredFactor = unit_spec(entry["unit"])
            totalStock = sum((item.quantity * unit_spec(item.unit)[1] for item in available if normalize_stock_name(item.name) == normalize_stock_name(entry["name"]) and unit_spec(item.unit)[0] == entry["kind"]), Decimal("0"))
            missing = max(Decimal("0"), entry["quantity"] - totalStock) / requiredFactor
            if missing > 0:
                items.append(RecipeShoppingNeed(name=entry["name"], quantity=missing, unit=entry["unit"], recipeTitles=sorted(entry["titles"])))
        return RecipeShoppingListResponse(recipeCount=len(recipes), items=items)

RecipeShoppingListServiceDep = Annotated[RecipeShoppingListService, Depends(RecipeShoppingListService)]
