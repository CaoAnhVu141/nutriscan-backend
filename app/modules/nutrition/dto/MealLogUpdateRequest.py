from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.modules.nutrition.enums.MealType import MealType


class MealLogUpdateRequest(BaseModel):
    logDate: date | None = None
    mealType: MealType | None = None
    displayName: str | None = Field(default=None, max_length=255)
    servings: Decimal | None = Field(default=None, gt=0, le=20)
    caloriesKcal: Decimal | None = Field(default=None, ge=0, le=Decimal("99999999.99"))
    proteinG: Decimal | None = Field(default=None, ge=0, le=Decimal("99999999.99"))
    carbsG: Decimal | None = Field(default=None, ge=0, le=Decimal("99999999.99"))
    fatG: Decimal | None = Field(default=None, ge=0, le=Decimal("99999999.99"))
    note: str | None = Field(default=None, max_length=255)
