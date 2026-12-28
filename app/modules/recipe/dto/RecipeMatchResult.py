from pydantic import BaseModel, Field

from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe
from app.modules.recipe.dto.IngredientAvailability import IngredientAvailability
from app.modules.recipe.enums.RecipeRejectReason import RecipeRejectReason


class RecipeMatchResult(BaseModel):

    recipe: GeneratedRecipe

    matchScore: int = Field(ge=0, le=100)

    availableIngredients: list[str] = Field(default_factory=list)
    missingIngredients: list[str] = Field(default_factory=list)
    unknownIngredients: list[str] = Field(default_factory=list)
    expiringIngredientsUsed: list[str] = Field(default_factory=list)
    ingredientAvailability: list[IngredientAvailability] = Field(default_factory=list)
    missingTools: list[str] = Field(default_factory=list)
    dislikedUsed: list[str] = Field(default_factory=list)

    isRejected: bool = False
    rejectReason: RecipeRejectReason | None = None
