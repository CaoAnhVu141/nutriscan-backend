from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field
from app.modules.recipe.dto.IngredientAvailability import IngredientAvailability
from app.modules.recipe.dto.GeneratedRecipe import StepIngredientUse
from app.modules.recipe.enums.RecipeDifficulty import RecipeDifficulty
from app.modules.recipe.enums.RecipeSource import RecipeSource


class RecipeIngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    quantity: Decimal | None
    unit: str | None
    isAvailable: bool
    note: str | None


class RecipeStepResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stepNumber: int
    instruction: str
    durationMinutes: int | None
    ingredientUses: list[StepIngredientUse] = Field(default_factory=list)
    completionCue: str | None = None


class RecipeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    userId: int
    title: str
    description: str | None
    imageUrl: str | None = None
    cuisine: str | None
    difficulty: RecipeDifficulty
    servings: int
    prepMinutes: int | None
    cookMinutes: int | None
    estimatedCost: Decimal | None
    caloriesPerServing: Decimal | None
    proteinG: Decimal | None
    carbsG: Decimal | None
    fatG: Decimal | None
    source: RecipeSource
    isFavorite: bool
    createdAt: datetime
    updatedAt: datetime

    ingredients: list[RecipeIngredientResponse] = Field(default_factory=list)
    steps: list[RecipeStepResponse] = Field(default_factory=list)
    ingredientAvailability: list[IngredientAvailability] = Field(default_factory=list)
    canCook: bool = False


class RecipeSuggestionResponse(BaseModel):

    recipe: RecipeResponse
    matchScore: int
    missingIngredients: list[str] = Field(default_factory=list)
    dislikedUsed: list[str] = Field(default_factory=list)
    ingredientAvailability: list[IngredientAvailability] = Field(
        default_factory=list
    )
    unknownIngredients: list[str] = Field(default_factory=list)
    expiringIngredientsUsed: list[str] = Field(default_factory=list)
    canCook: bool = False

    # Tính được dinh dưỡng cho bao nhiêu phần trăm số nguyên liệu.
    # Dưới 50% thì FE nên hiện "ước tính" thay vì con số chính xác.
    nutritionCoverage: int = Field(default=0, ge=0, le=100)
    availableIngredients: list[str] = Field(default_factory=list)
    explanation: str = ""
    nutritionContext: dict[str, str | int | None] | None = None
