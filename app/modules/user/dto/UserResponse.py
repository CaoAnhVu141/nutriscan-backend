from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, computed_field

from app.modules.user.enums.ActivityLevel import ActivityLevel
from app.modules.user.enums.DietStyle import DietStyle
from app.modules.user.enums.Gender import Gender
from app.modules.user.enums.RestrictionType import RestrictionType
from app.modules.user.enums.SpiceLevel import SpiceLevel
from app.modules.user.enums.WeightGoal import WeightGoal
from app.modules.user.service.CalorieCalculatorService import CalorieCalculatorService

class IngredientRestrictionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ingredientName: str
    restrictionType: RestrictionType


class FavoriteCuisineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cuisineName: str


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    gender: Gender | None = None
    birthDate: date | None = None
    heightCm: float | None = None
    weightKg: float | None = None
    activityLevel: ActivityLevel | None = None
    spiceLevel: SpiceLevel | None = None
    dietStyle: DietStyle | None = None
    weightGoal: WeightGoal | None = None
    dailyCalorieGoal: int | None = None
    budgetPerMeal: float | None = None

    @computed_field
    @property
    def age(self) -> int | None:
        return (
            CalorieCalculatorService.calculateAgeService(self.birthDate)
            if self.birthDate
            else None
        )

    @computed_field
    @property
    def suggestedDailyCalorie(self) -> int | None:
        return CalorieCalculatorService.suggestDailyCalorie(
            gender=self.gender,
            birthDate=self.birthDate,
            heightCm=self.heightCm,
            weightKg=self.weightKg,
            activityLevel=self.activityLevel,
            weightGoal=self.weightGoal,
        )


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    fullName: str | None = None
    avatarUrl: str | None = None
    createdAt: datetime

    profile: UserProfileResponse | None = None
    restrictions: list[IngredientRestrictionResponse] = []
    favoriteCuisines: list[FavoriteCuisineResponse] = []

