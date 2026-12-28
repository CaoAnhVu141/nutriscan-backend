from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.recipe.dto.RecipeResponse import RecipeResponse


class RecipeCookIngredientRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    recipeIngredientId: int = Field(gt=0)
    quantity: Decimal = Field(gt=0, max_digits=12, decimal_places=3)
    unit: str = Field(min_length=1, max_length=50)


class RecipeCookRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ingredients: list[RecipeCookIngredientRequest] = Field(min_length=1, max_length=50)

    @model_validator(mode="after")
    def uniqueIngredients(self):
        ids = [item.recipeIngredientId for item in self.ingredients]
        if len(ids) != len(set(ids)):
            raise ValueError("Một nguyên liệu không được chọn hai lần")
        return self


class PantryDeduction(BaseModel):
    pantryIngredientId: int
    name: str
    quantity: Decimal
    unit: str
    expiryDate: date


class RecipeCookItemPreview(BaseModel):
    recipeIngredientId: int
    name: str
    requestedQuantity: Decimal
    unit: str
    availableQuantity: Decimal
    missingQuantity: Decimal
    deductions: list[PantryDeduction] = Field(default_factory=list)


class RecipeCookPreviewResponse(BaseModel):
    recipeId: int
    canCook: bool
    items: list[RecipeCookItemPreview]


class RecipeCookResponse(BaseModel):
    recipe: RecipeResponse
    deductions: list[PantryDeduction]
