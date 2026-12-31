from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator

MealType = Literal["breakfast", "lunch", "dinner", "snack"]
Availability = Literal["enough", "insufficient", "unknown"]


class MealPlanCreateRequest(BaseModel):
    startDate: date
    days: int = Field(ge=3, le=7)
    servings: int = Field(default=2, ge=1, le=20)
    mealTypes: list[MealType] = Field(default_factory=lambda: ["lunch", "dinner"], min_length=1, max_length=4)
    maxMinutes: int | None = Field(default=None, ge=10, le=240)
    budgetPerMeal: Decimal | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def check_config(self):
        if len(set(self.mealTypes)) != len(self.mealTypes):
            raise ValueError("Không chọn trùng loại bữa")
        return self


class MealPlanSlotUpdate(BaseModel):
    recipeId: int | None = Field(default=None, gt=0)
    locked: bool | None = None

    @model_validator(mode="after")
    def check_change(self):
        if self.recipeId is None and self.locked is None:
            raise ValueError("Hãy chọn món hoặc trạng thái khóa")
        return self


class PlannedIngredient(BaseModel):
    name: str
    unit: str | None
    requiredQuantity: Decimal | None
    availableQuantity: Decimal | None
    missingQuantity: Decimal | None
    status: Availability


class PlannedMeal(BaseModel):
    date: date
    mealType: MealType
    recipeId: int | None
    title: str
    servings: int
    minutes: int | None
    estimatedCost: Decimal | None
    calories: Decimal | None
    locked: bool
    availability: Availability
    ingredients: list[PlannedIngredient]


class ShoppingNeed(BaseModel):
    name: str
    unit: str | None
    quantity: Decimal | None
    needsReview: bool = False


class MealPlanResponse(BaseModel):
    id: int
    startDate: date
    days: int
    servings: int
    mealTypes: list[MealType]
    maxMinutes: int | None
    budgetPerMeal: Decimal | None
    meals: list[PlannedMeal]
    shopping: list[ShoppingNeed]
    estimatedCost: Decimal | None
    warnings: list[str]
