from datetime import date

from app.modules.user.enums.ActivityLevel import ActivityLevel
from app.modules.user.enums.Gender import Gender
from app.modules.user.enums.WeightGoal import WeightGoal

ACTIVITY_FACTOR: dict[ActivityLevel, float] = {
    ActivityLevel.SEDENTARY: 1.2,
    ActivityLevel.LIGHT: 1.375,
    ActivityLevel.MODERATE: 1.55,
    ActivityLevel.ACTIVE: 1.725,
}

GOAL_ADJUSTMENT: dict[WeightGoal, int] = {
    WeightGoal.LOSE_WEIGHT: -500,
    WeightGoal.MAINTAIN: 0,
    WeightGoal.GAIN_MUSCLE: 300,
}

MIN_CALORIE = 1200


class CalorieCalculatorService:

    # fuc tính toán tuổi
    @staticmethod
    def calculateAgeService(birthDate: date, today: date | None = None) -> int:
        today = today or date.today()
        hadBirthDay = (today.month, today.day) >= (birthDate.month, birthDate.day)
        return today.year - birthDate.year - (0 if hadBirthDay else 1)


