from decimal import Decimal
from datetime import date, timedelta

from app.modules.recipe.dto.GeneratedRecipe import (
    GeneratedRecipe,
    GeneratedRecipeIngredient,
    GeneratedRecipeStep,
)
from app.modules.recipe.dto.IngredientAvailability import PantryStockItem
from app.modules.recipe.integration.RecipeGenerationInput import RecipeGenerationInput
from app.modules.recipe.integration.RecipePromptBuilder import RecipePromptBuilder
from app.modules.recipe.service.RuleEngine import RuleEngine, check_ingredient_quantity


def required(name: str, quantity: str | None, unit: str | None):
    return GeneratedRecipeIngredient(name=name, quantity=quantity, unit=unit)


def stock(name: str, quantity: str, unit: str):
    return PantryStockItem(name=name, quantity=quantity, unit=unit)


def test_combines_compatible_batches_and_reports_shortage():
    result = check_ingredient_quantity(
        required("Thịt bò", "300", "g"),
        [stock("thịt bò", "100", "g"), stock("Thịt bò", "0.1", "kg")],
    )
    assert result.status == "insufficient"
    assert result.availableQuantity == Decimal("200")
    assert result.missingQuantity == Decimal("100")


def test_enough_when_converted_stock_meets_required_quantity():
    result = check_ingredient_quantity(
        required("Sữa", "500", "ml"),
        [stock("Sữa", "0.5", "lít")],
    )
    assert result.status == "enough"
    assert result.missingQuantity == Decimal("0")


def test_keeps_vietnamese_accents_when_matching_names():
    result = check_ingredient_quantity(
        required("Cá", "1", "kg"),
        [stock("Cà", "1", "kg")],
    )
    assert result.status == "missing"


def test_unknown_when_units_cannot_be_combined():
    result = check_ingredient_quantity(
        required("Cà chua", "500", "g"),
        [stock("Cà chua", "2", "quả")],
    )
    assert result.status == "unknown"
    assert result.missingQuantity is None


def test_evaluate_recipe_uses_quantity_not_just_name():
    recipe = GeneratedRecipe(
        title="Bò xào",
        ingredients=[required("Thịt bò", "300", "g")],
        steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào thịt")],
    )
    generation_input = RecipeGenerationInput(
        availableIngredients=["Thịt bò"],
        pantryStock=[stock("Thịt bò", "100", "g")],
    )

    result = RuleEngine.evaluateRecipe(recipe, generation_input)

    assert result.availableIngredients == []
    assert result.missingIngredients == ["Thịt bò"]
    assert result.ingredientAvailability[0].missingQuantity == Decimal("200")
    assert result.matchScore == 88


def test_evaluate_recipe_keeps_unknown_separate_from_missing():
    recipe = GeneratedRecipe(
        title="Cà chua xào",
        ingredients=[required("Cà chua", "200", "g")],
        steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào cà chua")],
    )
    generation_input = RecipeGenerationInput(
        pantryStock=[stock("Cà chua", "2", "quả")],
    )

    result = RuleEngine.evaluateRecipe(recipe, generation_input)

    assert result.missingIngredients == []
    assert result.unknownIngredients == ["Cà chua"]
    assert result.matchScore == 94


def test_expiring_stock_is_in_prompt_and_wins_equal_score():
    expiring = PantryStockItem(
        name="Cà chua", quantity="300", unit="g",
        expiryDate=date.today() + timedelta(days=1),
    )
    fresh = PantryStockItem(
        name="Cà rốt", quantity="300", unit="g",
        expiryDate=date.today() + timedelta(days=10),
    )
    generation_input = RecipeGenerationInput(pantryStock=[expiring, fresh])
    recipes = [
        GeneratedRecipe(title="Cà rốt xào", ingredients=[required("Cà rốt", "100", "g")], steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào")]),
        GeneratedRecipe(title="Cà chua xào", ingredients=[required("Cà chua", "100", "g")], steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào")]),
    ]

    prompt = RecipePromptBuilder.buildUserPrompt(generation_input)
    results = RuleEngine.filterRecipes(recipes, generation_input)

    assert "Ưu tiên dùng trước" in prompt
    assert expiring.expiryDate.isoformat() in prompt
    assert results[0].recipe.title == "Cà chua xào"
    assert results[0].expiringIngredientsUsed == ["Cà chua"]


def test_expiring_preference_does_not_beat_better_quantity_match():
    generation_input = RecipeGenerationInput(pantryStock=[
        PantryStockItem(name="Cà chua", quantity="50", unit="g", expiryDate=date.today()),
        PantryStockItem(name="Cà rốt", quantity="300", unit="g", expiryDate=date.today() + timedelta(days=10)),
    ])
    recipes = [
        GeneratedRecipe(title="Thiếu cà chua", ingredients=[required("Cà chua", "100", "g")], steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào")]),
        GeneratedRecipe(title="Đủ cà rốt", ingredients=[required("Cà rốt", "100", "g")], steps=[GeneratedRecipeStep(stepNumber=1, instruction="Xào")]),
    ]

    results = RuleEngine.filterRecipes(recipes, generation_input)

    assert results[0].recipe.title == "Đủ cà rốt"
    assert results[1].expiringIngredientsUsed == []
