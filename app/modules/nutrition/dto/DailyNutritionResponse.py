from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.modules.nutrition.dto.MealLogResponse import MealLogResponse
from app.modules.nutrition.enums.MealType import MealType


class MealTypeSummary(BaseModel):
    mealType: MealType
    caloriesKcal: Decimal
    itemCount: int


class DailyNutritionResponse(BaseModel):

    logDate: date

    consumedCalories: Decimal
    proteinG: Decimal
    carbsG: Decimal
    fatG: Decimal

    # None khi user chưa đặt mục tiêu và cũng chưa đủ thông tin để BE tự tính
    goalCalories: int | None = None
    remainingCalories: Decimal | None = None
    progressPercent: int | None = Field(default=None, ge=0)

    byMealType: list[MealTypeSummary] = Field(default_factory=list)
    logs: list[MealLogResponse] = Field(default_factory=list)


class DailyCaloriePoint(BaseModel):
    logDate: date
    caloriesKcal: Decimal


class WeeklyNutritionResponse(BaseModel):

    points: list[DailyCaloriePoint] = Field(default_factory=list)
    goalCalories: int | None = None
    averageCalories: Decimal = Decimal("0")
