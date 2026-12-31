from decimal import Decimal
from pydantic import BaseModel, Field

class RecipeComparisonItem(BaseModel):
    recipeId: int
    title: str
    minutes: int | None
    estimatedCost: Decimal | None
    availableCount: int
    totalIngredientCount: int
    missingCount: int
    expiringCount: int
    caloriesPerServing: Decimal | None
    proteinG: Decimal | None

class RecipeComparisonRequest(BaseModel):
    recipeIds: list[int] = Field(min_length=2, max_length=2)

class RecipeComparisonResponse(BaseModel):
    items: list[RecipeComparisonItem]
    conclusion: str = Field(min_length=1, max_length=500)
