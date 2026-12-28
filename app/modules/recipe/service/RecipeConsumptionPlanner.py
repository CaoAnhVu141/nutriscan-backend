from datetime import date
from decimal import Decimal, ROUND_DOWN

from app.common.exception.base import BadRequestError
from app.modules.pantry.entity.Ingredient import Ingredient
from app.modules.recipe.dto.RecipeCook import (
    PantryDeduction,
    RecipeCookItemPreview,
    RecipeCookPreviewResponse,
    RecipeCookRequest,
)
from app.modules.recipe.entity.Recipe import Recipe
from app.modules.recipe.enums.RecipeError import RecipeError
from app.modules.recipe.service.RuleEngine import normalize_stock_name, unit_spec

QUANTITY_STEP = Decimal("0.001")


def plan_recipe_consumption(
    recipe: Recipe,
    request: RecipeCookRequest,
    stock: list[Ingredient],
) -> RecipeCookPreviewResponse:
    recipeIngredients = {item.id: item for item in recipe.ingredients}
    orderedStock = sorted(
        (item for item in stock if item.expiryDate >= date.today() and item.quantity > 0),
        key=lambda item: (item.expiryDate, item.id),
    )
    remaining = {item.id: item.quantity for item in orderedStock}
    items: list[RecipeCookItemPreview] = []

    for requested in request.ingredients:
        ingredient = recipeIngredients.get(requested.recipeIngredientId)
        if ingredient is None:
            raise BadRequestError(RecipeError.INVALID_COOK_INGREDIENT)

        kind, factor = unit_spec(requested.unit)
        matching = [
            batch for batch in orderedStock
            if normalize_stock_name(batch.name) == normalize_stock_name(ingredient.name)
            and unit_spec(batch.unit)[0] == kind
        ]
        available = sum(
            (remaining[batch.id] * unit_spec(batch.unit)[1] / factor for batch in matching),
            Decimal("0"),
        )
        neededBase = requested.quantity * factor
        deductions: list[PantryDeduction] = []

        for batch in matching:
            if neededBase <= 0:
                break
            batchFactor = unit_spec(batch.unit)[1]
            take = min(remaining[batch.id], neededBase / batchFactor)
            take = take.quantize(QUANTITY_STEP, rounding=ROUND_DOWN)
            if take <= 0:
                continue
            remaining[batch.id] -= take
            neededBase -= take * batchFactor
            deductions.append(PantryDeduction(
                pantryIngredientId=batch.id,
                name=batch.name,
                quantity=take,
                unit=batch.unit,
                expiryDate=batch.expiryDate,
            ))

        items.append(RecipeCookItemPreview(
            recipeIngredientId=ingredient.id,
            name=ingredient.name,
            requestedQuantity=requested.quantity,
            unit=requested.unit,
            availableQuantity=available,
            missingQuantity=max(Decimal("0"), neededBase / factor),
            deductions=deductions,
        ))

    return RecipeCookPreviewResponse(
        recipeId=recipe.id,
        canCook=all(item.missingQuantity == 0 for item in items),
        items=items,
    )
