from pydantic import BaseModel, Field

from app.modules.user.enums.DietStyle import DietStyle
from app.modules.user.enums.SpiceLevel import SpiceLevel
from app.modules.recipe.dto.IngredientAvailability import PantryStockItem
from app.modules.recipe.dto.RecipeFeedback import FeedbackMemory


class RecipeGenerationInput(BaseModel):

    availableIngredients: list[str] = Field(default_factory=list)
    excludedIngredients: list[str] = Field(default_factory=list)
    availableTools: list[str] = Field(default_factory=list)

    # Dị ứng: cấm tuyệt đối. Không thích: hạn chế, vẫn chấp nhận nếu bí.
    allergicIngredients: list[str] = Field(default_factory=list)
    dislikedIngredients: list[str] = Field(default_factory=list)

    favoriteCuisines: list[str] = Field(default_factory=list)
    pantryStock: list[PantryStockItem] = Field(default_factory=list)
    feedbackHistory: list[FeedbackMemory] = Field(default_factory=list)

    spiceLevel: SpiceLevel | None = None
    dietStyle: DietStyle | None = None
    budgetPerMeal: float | None = Field(default=None, ge=0)

    servings: int = Field(default=2, ge=1, le=20)
    recipeCount: int = Field(default=3, ge=1, le=5)
    naturalLanguageRequest: str | None = Field(default=None, max_length=300)
    nutritionContext: dict[str, str | int | None] | None = None
