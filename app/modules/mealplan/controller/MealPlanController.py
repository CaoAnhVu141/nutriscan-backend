from fastapi import APIRouter, status

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.mealplan.dto.MealPlanSchemas import MealPlanCreateRequest, MealPlanResponse, MealPlanSlotUpdate
from app.modules.mealplan.service.MealPlanService import MealPlanServiceDep
from app.modules.mealplan.dto.PrepPlanSchemas import PrepPlanResponse
from app.modules.mealplan.service.PrepPlanService import PrepPlanServiceDep

router = APIRouter(prefix="/meal-plans", tags=["Meal Plans"])

@router.post("/{planId}/prep-plan", response_model=ApiResponse[PrepPlanResponse])
async def createPrepPlan(planId: int, user: CurrentUser, service: PrepPlanServiceDep):
    return ApiResponse.ok(await service.create(planId, user.id))


@router.get("/latest", response_model=ApiResponse[MealPlanResponse | None])
async def latestMealPlan(user: CurrentUser, service: MealPlanServiceDep):
    return ApiResponse.ok(await service.latest(user))


@router.post("", response_model=ApiResponse[MealPlanResponse], status_code=status.HTTP_201_CREATED)
async def createMealPlan(request: MealPlanCreateRequest, user: CurrentUser, service: MealPlanServiceDep):
    return ApiResponse.ok(await service.create(user, request))


@router.get("/{planId}", response_model=ApiResponse[MealPlanResponse])
async def getMealPlan(planId: int, user: CurrentUser, service: MealPlanServiceDep):
    return ApiResponse.ok(await service.get(planId, user))


@router.get("/{planId}/candidates", response_model=ApiResponse[list[dict]])
async def eligibleMealPlanCandidates(planId: int, user: CurrentUser, service: MealPlanServiceDep):
    return ApiResponse.ok(await service.eligibleCandidates(planId, user))


@router.patch("/{planId}/meals/{index}", response_model=ApiResponse[MealPlanResponse])
async def updateMeal(planId: int, index: int, change: MealPlanSlotUpdate, user: CurrentUser, service: MealPlanServiceDep):
    return ApiResponse.ok(await service.updateSlot(planId, index, user, change))


@router.post("/{planId}/regenerate", response_model=ApiResponse[MealPlanResponse])
async def regenerateMealPlan(planId: int, user: CurrentUser, service: MealPlanServiceDep):
    return ApiResponse.ok(await service.regenerate(planId, user))


@router.delete("/{planId}", response_model=ApiResponse[None])
async def deleteMealPlan(planId: int, user: CurrentUser, service: MealPlanServiceDep):
    await service.delete(planId, user)
    return ApiResponse.ok(None)
