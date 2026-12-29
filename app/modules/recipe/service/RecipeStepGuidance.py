"""Chỉ lưu định lượng theo bước khi khớp với tổng lượng của công thức."""

from decimal import Decimal

from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe
from app.modules.recipe.service.RuleEngine import normalize_stock_name, unit_spec


def validated_step_uses(recipe: GeneratedRecipe) -> list[list[dict]]:
    empty = [[] for _ in recipe.steps]
    if not any(step.ingredientUses for step in recipe.steps):
        return empty

    totals: dict[tuple[str, str], Decimal] = {}
    for ingredient in recipe.ingredients:
        if ingredient.quantity is None or not ingredient.unit:
            return empty
        kind, factor = unit_spec(ingredient.unit)
        key = (normalize_stock_name(ingredient.name), kind)
        totals[key] = totals.get(key, Decimal("0")) + ingredient.quantity * factor

    used: dict[tuple[str, str], Decimal] = {}
    serialized: list[list[dict]] = []
    for step in recipe.steps:
        step_items: list[dict] = []
        for item in step.ingredientUses:
            kind, factor = unit_spec(item.unit)
            key = (normalize_stock_name(item.name), kind)
            if key not in totals:
                return empty
            used[key] = used.get(key, Decimal("0")) + item.quantity * factor
            step_items.append(item.model_dump(mode="json"))
        serialized.append(step_items)

    for key, expected in totals.items():
        tolerance = max(Decimal("0.001"), expected * Decimal("0.005"))
        if abs(used.get(key, Decimal("0")) - expected) > tolerance:
            return empty
    return serialized
