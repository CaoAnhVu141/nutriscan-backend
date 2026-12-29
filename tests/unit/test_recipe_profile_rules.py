from app.modules.recipe.dto.GeneratedRecipe import (
    GeneratedRecipe,
    GeneratedRecipeIngredient,
    GeneratedRecipeStep,
)
from app.modules.recipe.dto.IngredientAvailability import PantryStockItem
from app.modules.recipe.enums.RecipeRejectReason import RecipeRejectReason
from app.modules.recipe.integration.RecipeGenerationInput import RecipeGenerationInput
from app.modules.recipe.integration.RecipePromptBuilder import RecipePromptBuilder
from app.modules.recipe.service.RecipeProfileRules import matches_favorite_cuisine
from app.modules.recipe.service.RuleEngine import RuleEngine
from app.modules.user.enums.DietStyle import DietStyle


def recipe(title: str, *ingredients: str, cuisine: str | None = None) -> GeneratedRecipe:
    return GeneratedRecipe(
        title=title,
        cuisine=cuisine,
        ingredients=[GeneratedRecipeIngredient(name=name, quantity="100", unit="g") for name in ingredients],
        steps=[GeneratedRecipeStep(stepNumber=1, instruction="Nấu chín")],
    )


def generation_input(*stock_names: str, **overrides) -> RecipeGenerationInput:
    return RecipeGenerationInput(
        pantryStock=[PantryStockItem(name=name, quantity="200", unit="g") for name in stock_names],
        **overrides,
    )


def test_vegetarian_rejects_animal_meat_sauces_and_unclear_stock():
    current = generation_input(dietStyle=DietStyle.VEGETARIAN)
    for name in ("Thịt gà", "Cá hồi", "Nước mắm", "Dầu hào", "Nước dùng", "Hạt nêm"):
        result = RuleEngine.evaluateRecipe(recipe("Món thử", name), current)
        assert result.isRejected, name
        assert result.rejectReason == RecipeRejectReason.DIET_STYLE

    for name in ("Trứng gà", "Trứng vịt", "Sữa bò", "Phô mai", "Nước dùng rau củ", "Hạt nêm nấm"):
        assert not RuleEngine.evaluateRecipe(recipe("Món chay", name), current).isRejected, name


def test_vegan_rejects_egg_dairy_honey_but_keeps_plant_alternatives():
    current = generation_input(dietStyle=DietStyle.VEGAN)
    for name in ("Trứng gà", "Sữa bò", "Phô mai", "Mật ong", "Mayonnaise"):
        assert RuleEngine.evaluateRecipe(recipe("Món thử", name), current).rejectReason == RecipeRejectReason.DIET_STYLE

    for name in ("Sữa dừa", "Sữa đậu nành", "Bơ đậu phộng", "Nước dùng rau củ", "Thịt chay"):
        assert not RuleEngine.evaluateRecipe(recipe("Món thuần chay", name), current).isRejected, name


def test_allergy_matching_keeps_accents_and_recognizes_common_aliases():
    fish_allergy = generation_input(allergicIngredients=["Cá"])
    assert not RuleEngine.evaluateRecipe(recipe("Cà chua xào", "Cà chua"), fish_allergy).isRejected
    assert RuleEngine.evaluateRecipe(recipe("Cá kho", "Cá hồi"), fish_allergy).rejectReason == RecipeRejectReason.ALLERGEN

    peanut_allergy = generation_input(allergicIngredients=["Đậu phộng"])
    assert RuleEngine.evaluateRecipe(recipe("Lạc rang", "Lạc"), peanut_allergy).rejectReason == RecipeRejectReason.ALLERGEN
    assert RuleEngine.evaluateRecipe(recipe("Sốt peanut", "Peanut butter"), peanut_allergy).rejectReason == RecipeRejectReason.ALLERGEN

    seafood_allergy = generation_input(allergicIngredients=["Hải sản"])
    assert RuleEngine.evaluateRecipe(recipe("Tôm hấp", "Tôm"), seafood_allergy).rejectReason == RecipeRejectReason.ALLERGEN

    assert RuleEngine.evaluateRecipe(
        recipe("Sốt trứng", "Mayonnaise"), generation_input(allergicIngredients=["Trứng"])
    ).rejectReason == RecipeRejectReason.ALLERGEN
    assert RuleEngine.evaluateRecipe(
        recipe("Mì phô mai", "Phô mai"), generation_input(allergicIngredients=["Sữa"])
    ).rejectReason == RecipeRejectReason.ALLERGEN
    assert not RuleEngine.evaluateRecipe(
        recipe("Sinh tố dừa", "Sữa dừa"), generation_input(allergicIngredients=["Sữa"])
    ).isRejected
    assert RuleEngine.evaluateRecipe(
        recipe("Đậu phụ", "Tofu"), generation_input(allergicIngredients=["Đậu nành"])
    ).rejectReason == RecipeRejectReason.ALLERGEN


def test_hidden_animal_or_allergen_in_step_is_rejected():
    dish = recipe("Rau xào", "Rau cải")
    dish.steps[0].instruction = "Xào rau, nêm nước mắm và rắc đậu phộng."
    assert RuleEngine.evaluateRecipe(
        dish, generation_input(dietStyle=DietStyle.VEGETARIAN)
    ).rejectReason == RecipeRejectReason.DIET_STYLE
    assert RuleEngine.evaluateRecipe(
        dish, generation_input(allergicIngredients=["Đậu phộng"])
    ).rejectReason == RecipeRejectReason.ALLERGEN


def test_favorite_cuisine_wins_tie_but_not_quantity_match():
    current = generation_input("Đậu phụ", favoriteCuisines=["Nhật Bản"])
    vietnamese = recipe("Đậu phụ kho", "Đậu phụ", cuisine="vietnamese")
    japanese = recipe("Đậu phụ Nhật", "Đậu phụ", cuisine="japanese")
    ranked = RuleEngine.filterRecipes([vietnamese, japanese], current)
    assert ranked[0].recipe.title == "Đậu phụ Nhật"
    assert matches_favorite_cuisine(recipe("Khác", "Đậu phụ", cuisine="Nhật Bản"), ["Japanese"])

    missing_japanese = recipe("Món thiếu", "Thịt bò", cuisine="japanese")
    ranked = RuleEngine.filterRecipes([missing_japanese, vietnamese], current)
    assert ranked[0].recipe.title == "Đậu phụ kho"


def test_prompt_explains_profile_rules_and_cuisine_preference():
    current = generation_input(
        dietStyle=DietStyle.VEGETARIAN,
        favoriteCuisines=["Nhật Bản"],
        allergicIngredients=["Đậu phộng"],
    )
    messages = RecipePromptBuilder.buildMessages(current)
    assert "không mặc định" in messages[0]["content"]
    assert "Chế độ ăn BẮT BUỘC: Ăn chay" in messages[1]["content"]
    assert "Ẩm thực yêu thích: Nhật Bản" in messages[1]["content"]
    assert '"cuisine": "japanese"' in messages[1]["content"]
    assert "Đậu phộng" in messages[1]["content"]
