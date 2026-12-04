from datetime import date

from pydantic import BaseModel, Field

from app.modules.user.enums.ActivityLevel import ActivityLevel
from app.modules.user.enums.DietStyle import DietStyle
from app.modules.user.enums.Gender import Gender
from app.modules.user.enums.SpiceLevel import SpiceLevel
from app.modules.user.enums.WeightGoal import WeightGoal


class UpdateUserProfileRequest(BaseModel):

    gender: Gender | None = None
    birthDate: date | None = None
    heightCm: float | None = Field(default=None, gt=0, le=300)
    weightKg: float | None = Field(default=None, gt=0, le=500)
    activityLevel: ActivityLevel | None = None

    spiceLevel: SpiceLevel | None = None
    dietStyle: DietStyle | None = None

    weightGoal: WeightGoal | None = None
    dailyCalorieGoal: int | None = Field(default=None, ge=500, le=10000)
    budgetPerMeal: float | None = Field(default=None, ge=0)
