from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace

from app.modules.recipe.dto.GeneratedRecipe import (
    GeneratedRecipe, GeneratedRecipeIngredient, GeneratedRecipeStep, StepIngredientUse,
)
from app.modules.recipe.dto.RecipeResponse import RecipeResponse
from app.modules.recipe.dto.RecipeMatchResult import RecipeMatchResult
from app.modules.recipe.service.RecipeService import RecipeService
from app.modules.recipe.service.RecipeStepGuidance import validated_step_uses


def generated(first: str = "100", second: str = "100") -> GeneratedRecipe:
    return GeneratedRecipe(
        title="Đậu phụ áp chảo",
        ingredients=[GeneratedRecipeIngredient(name="Đậu phụ", quantity="200", unit="g")],
        steps=[
            GeneratedRecipeStep(
                stepNumber=1, instruction="Cắt đậu phụ", durationMinutes=3,
                ingredientUses=[StepIngredientUse(name="Đậu phụ", quantity=first, unit="g")],
                completionCue="Miếng đậu đều nhau",
            ),
            GeneratedRecipeStep(
                stepNumber=2, instruction="Áp chảo đậu phụ", durationMinutes=8,
                ingredientUses=[StepIngredientUse(name="Đậu phụ", quantity=second, unit="g")],
                completionCue="Mặt đậu vàng đều",
            ),
        ],
    )


def test_step_quantities_are_saved_only_when_they_match_recipe_total():
    valid = generated()
    assert validated_step_uses(valid)[0][0]["quantity"] == "100"
    entity = RecipeService.toEntity(RecipeMatchResult(recipe=valid, matchScore=100), 1)
    assert entity.steps[0].ingredientUses[0]["name"] == "Đậu phụ"
    assert entity.steps[0].completionCue == "Miếng đậu đều nhau"

    invalid = generated("150", "150")
    assert validated_step_uses(invalid) == [[], []]
    invalid_entity = RecipeService.toEntity(RecipeMatchResult(recipe=invalid, matchScore=100), 1)
    assert invalid_entity.steps[0].ingredientUses == []
    assert invalid_entity.steps[0].completionCue == "Miếng đậu đều nhau"


def test_serving_preview_scales_step_quantities_without_changing_source():
    source = RecipeService.toEntity(RecipeMatchResult(recipe=generated(), matchScore=100), 1)
    source.id = 1
    source.servings = 2
    source.difficulty = "medium"
    source.source = "ai_generated"
    source.createdAt = datetime.now()
    source.updatedAt = datetime.now()
    source.isFavorite = False
    source.caloriesPerServing = None
    source.proteinG = None
    source.carbsG = None
    source.fatG = None
    source.estimatedCost = None
    for index, ingredient in enumerate(source.ingredients, 1):
        ingredient.id = index
        ingredient.isAvailable = False
    for index, step in enumerate(source.steps, 1):
        step.id = index

    original = RecipeResponse.model_validate(source)
    preview = RecipeService.toScaledRecipeResponse(source, [], 4)

    assert original.steps[0].ingredientUses[0].quantity == Decimal("100")
    assert preview.steps[0].ingredientUses[0].quantity == Decimal("200.000")
    assert source.steps[0].ingredientUses[0]["quantity"] == "100"
