from decimal import Decimal

from pydantic import BaseModel, Field


class MealNutritionPreview(BaseModel):
    recipeId: int
    servings: Decimal = Field(gt=0, le=20)
    caloriesKcal: Decimal | None = None
    proteinG: Decimal | None = None
    carbsG: Decimal | None = None
    fatG: Decimal | None = None
    coveragePercent: int = Field(ge=0, le=100)
    skippedIngredients: list[str] = Field(default_factory=list)
