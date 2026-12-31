from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, File, Query, UploadFile, status

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.nutrition.dto.DailyNutritionResponse import (
    DailyNutritionResponse,
    WeeklyNutritionResponse,
)
from app.modules.nutrition.dto.MealLogCreateRequest import MealLogCreateRequest
from app.modules.nutrition.dto.MealLogResponse import MealLogResponse
from app.modules.nutrition.dto.MealLogUpdateRequest import MealLogUpdateRequest
from app.modules.nutrition.dto.MealNutritionPreview import MealNutritionPreview
from app.modules.nutrition.enums.NutritionSuccess import NutritionSuccess
from app.modules.nutrition.service.MealLogService import MealLogServiceDep
from app.modules.nutrition.service.MealPhotoAnalysisService import MealPhotoAnalysisServiceDep
from app.modules.nutrition.dto.MealPhotoAnalysis import MealPhotoAnalysisResponse

router = APIRouter(prefix="/nutrition", tags=["Nutrition"])

@router.post("/meal-photo/analyze", response_model=ApiResponse[MealPhotoAnalysisResponse], summary="Ước lượng dinh dưỡng từ ảnh bữa ăn")
async def analyzeMealPhoto(currentUser: CurrentUser, service: MealPhotoAnalysisServiceDep, image: UploadFile = File(...)):
    return ApiResponse.ok(await service.analyze(image))


@router.get(
    "/recipes/{recipeId}/preview",
    response_model=ApiResponse[MealNutritionPreview],
    summary="Xem ước tính dinh dưỡng của công thức theo khẩu phần đã ăn",
)
async def previewRecipeNutrition(
    recipeId: int,
    currentUser: CurrentUser,
    service: MealLogServiceDep,
    servings: Annotated[Decimal, Query(gt=0, le=20)] = Decimal("1"),
):
    return ApiResponse.ok(await service.previewRecipeNutrition(recipeId, currentUser.id, servings))


@router.get(
    "/daily",
    response_model=ApiResponse[DailyNutritionResponse],
    summary="Tổng kết dinh dưỡng trong ngày",
)
async def getDailyNutrition(
    currentUser: CurrentUser,
    service: MealLogServiceDep,
    logDate: Annotated[date | None, Query()] = None,
):
    summary = await service.getDailyNutrition(user=currentUser, logDate=logDate)
    return ApiResponse.ok(summary)


@router.get(
    "/weekly",
    response_model=ApiResponse[WeeklyNutritionResponse],
    summary="Calo 7 ngày gần nhất",
)
async def getWeeklyNutrition(
    currentUser: CurrentUser,
    service: MealLogServiceDep,
    endDate: Annotated[date | None, Query()] = None,
):
    summary = await service.getWeeklyNutrition(user=currentUser, endDate=endDate)
    return ApiResponse.ok(summary)


@router.post(
    "/logs",
    response_model=ApiResponse[MealLogResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Ghi một bữa ăn vào nhật ký",
)
async def createMealLog(
    request: MealLogCreateRequest,
    currentUser: CurrentUser,
    service: MealLogServiceDep,
):
    mealLog = await service.createMealLog(user=currentUser, request=request)
    return ApiResponse.ok(
        MealLogResponse.model_validate(mealLog),
        NutritionSuccess.MEAL_LOGGED,
    )


@router.patch(
    "/logs/{mealLogId}",
    response_model=ApiResponse[MealLogResponse],
    summary="Sửa một bản ghi nhật ký",
)
async def updateMealLog(
    mealLogId: int,
    request: MealLogUpdateRequest,
    currentUser: CurrentUser,
    service: MealLogServiceDep,
):
    mealLog = await service.updateMealLog(
        mealLogId=mealLogId, userId=currentUser.id, request=request
    )
    return ApiResponse.ok(
        MealLogResponse.model_validate(mealLog),
        NutritionSuccess.MEAL_LOG_UPDATED,
    )


@router.delete(
    "/logs/{mealLogId}",
    response_model=ApiResponse[None],
    summary="Xoá một bản ghi nhật ký",
)
async def deleteMealLog(
    mealLogId: int,
    currentUser: CurrentUser,
    service: MealLogServiceDep,
):
    await service.deleteMealLog(mealLogId=mealLogId, userId=currentUser.id)
    return ApiResponse.ok(None, NutritionSuccess.MEAL_LOG_DELETED)
