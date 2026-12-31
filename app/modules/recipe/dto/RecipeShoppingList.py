from decimal import Decimal
from pydantic import BaseModel, Field

class RecipeShoppingListRequest(BaseModel):
    recipeIds: list[int] = Field(min_length=1, max_length=30)

class RecipeShoppingNeed(BaseModel):
    name: str
    quantity: Decimal | None
    unit: str | None
    recipeTitles: list[str] = Field(default_factory=list)

class RecipeShoppingListResponse(BaseModel):
    recipeCount: int
    items: list[RecipeShoppingNeed] = Field(default_factory=list)
