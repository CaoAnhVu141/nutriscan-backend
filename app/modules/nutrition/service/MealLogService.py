from datetime import date, timedelta
from decimal import Decimal
from typing import Annotated

from fastapi import Depends

from app.common.exception.base import BadRequestError, NotFoundError
from app.modules.nutrition.dto.DailyNutritionResponse import (
    DailyCaloriePoint,
    DailyNutritionResponse,
    MealTypeSummary,
    WeeklyNutritionResponse,
)
from app.modules.nutrition.dto.MealLogCreateRequest import MealLogCreateRequest
from app.modules.nutrition.dto.MealLogResponse import MealLogResponse
from app.modules.nutrition.dto.MealLogUpdateRequest import MealLogUpdateRequest
from app.modules.nutrition.dto.MealNutritionPreview import MealNutritionPreview
from app.modules.nutrition.entity.MealLog import MealLog
from app.modules.nutrition.enums.MealType import MealType
from app.modules.nutrition.enums.NutritionError import NutritionError
from app.modules.nutrition.repository.MealLogRepository import MealLogRepositoryDep
from app.modules.nutrition.service.NutritionService import NutritionServiceDep
from app.modules.recipe.repository.RecipeRepository import RecipeRepositoryDep
from app.modules.recipe.enums.RecipeError import RecipeError
from app.modules.user.entity.User import User
from app.modules.user.service.CalorieCalculatorService import (
    CalorieCalculatorService,
)

WEEK_DAYS = 7


class MealLogService:

    def __init__(
        self,
        mealLogRepository: MealLogRepositoryDep,
        recipeRepository: RecipeRepositoryDep,
        nutritionService: NutritionServiceDep,
    ) -> None:
        self.mealLogRepository = mealLogRepository
        self.recipeRepository = recipeRepository
        self.nutritionService = nutritionService

    @staticmethod
    def multiply(value: Decimal | None, servings: Decimal) -> Decimal | None:
        return None if value is None else value * servings

    def nutritionPreviewForRecipe(self, recipe, servings: Decimal) -> MealNutritionPreview:
        nutrition = self.nutritionService.calculateForRecipe(recipe)
        has_estimate = nutrition.coveragePercent > 0
        return MealNutritionPreview(
            recipeId=recipe.id,
            servings=servings,
            caloriesKcal=self.multiply(nutrition.caloriesPerServing, servings) if has_estimate else None,
            proteinG=self.multiply(nutrition.proteinG, servings) if has_estimate else None,
            carbsG=self.multiply(nutrition.carbsG, servings) if has_estimate else None,
            fatG=self.multiply(nutrition.fatG, servings) if has_estimate else None,
            coveragePercent=nutrition.coveragePercent,
            skippedIngredients=nutrition.skippedIngredients,
        )

    async def previewRecipeNutrition(self, recipeId: int, userId: int, servings: Decimal) -> MealNutritionPreview:
        recipe = await self.recipeRepository.findByIdAndUserId(recipeId=recipeId, userId=userId)
        if recipe is None:
            raise NotFoundError(RecipeError.RECIPE_NOT_FOUND)
        return self.nutritionPreviewForRecipe(recipe, servings)

    @staticmethod
    def resolveGoalCalories(user: User) -> int | None:
        profile = user.profile
        if profile is None:
            return None

        if profile.dailyCalorieGoal is not None:
            return profile.dailyCalorieGoal

        return CalorieCalculatorService.suggestDailyCalorie(
            gender=profile.gender,
            birthDate=profile.birthDate,
            heightCm=profile.heightCm,
            weightKg=profile.weightKg,
            activityLevel=profile.activityLevel,
            weightGoal=profile.weightGoal,
        )

    async def createMealLog(
        self,
        user: User,
        request: MealLogCreateRequest,
    ) -> MealLog:

        servings = request.servings
        logDate = request.logDate or date.today()

        if request.recipeId is not None:
            recipe = await self.recipeRepository.findByIdAndUserId(
                recipeId=request.recipeId, userId=user.id
            )
            if recipe is None:
                raise NotFoundError(RecipeError.RECIPE_NOT_FOUND)

            # Tính lại từ định lượng công thức để cả món cũ cũng có ước tính mới.
            preview = self.nutritionPreviewForRecipe(recipe, servings)
            def nutrition_value(field: str) -> Decimal | None:
                return getattr(request, field) if field in request.model_fields_set else getattr(preview, field)

            mealLog = MealLog(
                userId=user.id,
                logDate=logDate,
                mealType=request.mealType.value,
                recipeId=recipe.id,
                displayName=request.displayName or recipe.title,
                servings=servings,
                caloriesKcal=nutrition_value("caloriesKcal"),
                proteinG=nutrition_value("proteinG"),
                carbsG=nutrition_value("carbsG"),
                fatG=nutrition_value("fatG"),
                note=request.note,
            )
            return await self.mealLogRepository.save(mealLog)

        if not request.displayName or not request.displayName.strip():
            raise BadRequestError(NutritionError.MEAL_SOURCE_REQUIRED)

        # Món nhập tay: số liệu người dùng nhập đã là tổng, không nhân thêm
        mealLog = MealLog(
            userId=user.id,
            logDate=logDate,
            mealType=request.mealType.value,
            recipeId=None,
            displayName=request.displayName.strip(),
            servings=servings,
            caloriesKcal=request.caloriesKcal,
            proteinG=request.proteinG,
            carbsG=request.carbsG,
            fatG=request.fatG,
            note=request.note,
        )
        return await self.mealLogRepository.save(mealLog)

    async def getMealLogById(self, mealLogId: int, userId: int) -> MealLog:
        mealLog = await self.mealLogRepository.findByIdAndUserId(
            mealLogId=mealLogId, userId=userId
        )
        if mealLog is None:
            raise NotFoundError(NutritionError.MEAL_LOG_NOT_FOUND)
        return mealLog

    async def updateMealLog(
        self,
        mealLogId: int,
        userId: int,
        request: MealLogUpdateRequest,
    ) -> MealLog:
        mealLog = await self.getMealLogById(mealLogId=mealLogId, userId=userId)

        updateData = request.model_dump(exclude_unset=True)
        if not updateData:
            raise BadRequestError(NutritionError.NO_UPDATE_DATA)

        for field, value in updateData.items():
            if field == "mealType" and value is not None:
                value = value.value
            setattr(mealLog, field, value)

        return await self.mealLogRepository.update(mealLog)

    async def deleteMealLog(self, mealLogId: int, userId: int) -> None:
        mealLog = await self.getMealLogById(mealLogId=mealLogId, userId=userId)
        await self.mealLogRepository.delete(mealLog)

    async def getDailyNutrition(
        self,
        user: User,
        logDate: date | None = None,
    ) -> DailyNutritionResponse:

        targetDate = logDate or date.today()

        logs = await self.mealLogRepository.findAllByUserIdAndDate(
            userId=user.id, logDate=targetDate
        )

        consumed = sum((item.caloriesKcal or Decimal("0") for item in logs), Decimal("0"))
        protein = sum((item.proteinG or Decimal("0") for item in logs), Decimal("0"))
        carbs = sum((item.carbsG or Decimal("0") for item in logs), Decimal("0"))
        fat = sum((item.fatG or Decimal("0") for item in logs), Decimal("0"))

        byMealType: list[MealTypeSummary] = []
        for mealType in MealType:
            group = [item for item in logs if item.mealType == mealType.value]
            if not group:
                continue
            byMealType.append(
                MealTypeSummary(
                    mealType=mealType,
                    caloriesKcal=sum(
                        (item.caloriesKcal or Decimal("0") for item in group),
                        Decimal("0"),
                    ),
                    itemCount=len(group),
                )
            )

        goal = self.resolveGoalCalories(user)

        remaining: Decimal | None = None
        progress: int | None = None
        if goal is not None and goal > 0:
            remaining = Decimal(goal) - consumed
            progress = int((consumed / Decimal(goal) * 100).to_integral_value())

        return DailyNutritionResponse(
            logDate=targetDate,
            consumedCalories=consumed,
            proteinG=protein,
            carbsG=carbs,
            fatG=fat,
            goalCalories=goal,
            remainingCalories=remaining,
            progressPercent=progress,
            byMealType=byMealType,
            logs=[MealLogResponse.model_validate(item) for item in logs],
        )

    async def getWeeklyNutrition(
        self,
        user: User,
        endDate: date | None = None,
    ) -> WeeklyNutritionResponse:

        lastDate = endDate or date.today()
        firstDate = lastDate - timedelta(days=WEEK_DAYS - 1)

        totals = await self.mealLogRepository.sumCaloriesByDateRange(
            userId=user.id, startDate=firstDate, endDate=lastDate
        )

        # Ngày không ăn gì vẫn phải có điểm 0, nếu không biểu đồ sẽ nhảy cột
        points = [
            DailyCaloriePoint(
                logDate=firstDate + timedelta(days=offset),
                caloriesKcal=Decimal(
                    str(totals.get(firstDate + timedelta(days=offset), 0))
                ),
            )
            for offset in range(WEEK_DAYS)
        ]

        total = sum((point.caloriesKcal for point in points), Decimal("0"))

        return WeeklyNutritionResponse(
            points=points,
            goalCalories=self.resolveGoalCalories(user),
            averageCalories=(total / WEEK_DAYS).quantize(Decimal("0.01")),
        )


MealLogServiceDep = Annotated[MealLogService, Depends(MealLogService)]
