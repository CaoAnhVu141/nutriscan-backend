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


    # func tính năng lượng chuyển hóa cơ bản
    @staticmethod
    def calculateBmrService(gender: Gender, age: int, heightCm: float, weightKg: float) -> float:
        base = 10 * weightKg + 6.25 * heightCm - 5 * age
        if gender == Gender.MALE:
            return base + 5
        if gender == Gender.FEMALE:
            return base - 161
        return base - 78


    @classmethod
    def suggestDailyCalorie(
        cls,
        gender: Gender | None,
        birthDate: date | None,
        heightCm: float | None,
        weightKg: float | None,
        activityLevel: ActivityLevel | None,
        weightGoal: WeightGoal | None,
    ) -> int | None:
        if gender is None or birthDate is None or heightCm is None or weightKg is None:
            return None

        age = cls.calculateAgeService(birthDate)
        if age <= 0 or age > 120:
            return None

        bmr = cls.calculateBmrService(gender, age, heightCm, weightKg)
        tdee = bmr * ACTIVITY_FACTOR.get(activityLevel, ACTIVITY_FACTOR[ActivityLevel.SEDENTARY])
        target = tdee + GOAL_ADJUSTMENT.get(weightGoal, 0)

        return max(MIN_CALORIE, round(target))

