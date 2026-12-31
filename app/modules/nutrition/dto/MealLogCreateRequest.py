from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.modules.nutrition.enums.MealType import MealType


class MealLogCreateRequest(BaseModel):

    logDate: date | None = None  # None = hôm nay
    mealType: MealType = MealType.LUNCH

    recipeId: int | None = None
    displayName: str | None = Field(default=None, max_length=255)

    servings: Decimal = Field(default=Decimal("1"), gt=0, le=20)

    caloriesKcal: Decimal | None = Field(default=None, ge=0, le=Decimal("99999999.99"))
    proteinG: Decimal | None = Field(default=None, ge=0, le=Decimal("99999999.99"))
    carbsG: Decimal | None = Field(default=None, ge=0, le=Decimal("99999999.99"))
    fatG: Decimal | None = Field(default=None, ge=0, le=Decimal("99999999.99"))

    note: str | None = Field(default=None, max_length=255)
