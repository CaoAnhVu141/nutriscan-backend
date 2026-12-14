from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.modules.nutrition.enums.MealType import MealType


class MealLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    userId: int
    logDate: date
    mealType: MealType
    recipeId: int | None
    displayName: str
    servings: Decimal
    caloriesKcal: Decimal | None
    proteinG: Decimal | None
    carbsG: Decimal | None
    fatG: Decimal | None
    note: str | None
    createdAt: datetime
    updatedAt: datetime
