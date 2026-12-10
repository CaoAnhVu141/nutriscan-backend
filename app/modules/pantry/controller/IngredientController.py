from typing import Annotated

from fastapi import APIRouter, Query, status

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.pantry.dto.IngredientCreateRequest import IngredientCreateRequest
from app.modules.pantry.dto.IngredientResponse import IngredientResponse
from app.modules.pantry.dto.IngredientUpdateRequest import IngredientUpdateRequest
from app.modules.pantry.enums.PantrySuccess import PantrySuccess
from app.modules.pantry.service.IngredientService import IngredientServiceDep
from app.modules.pantry.enums.IngredientCategory import IngredientCategory
from app.modules.pantry.enums.IngredientFreshness import IngredientFreshness
router = APIRouter(prefix="/pantry/ingredients", tags=["Pantry - Ingredients"])


@router.post(
    "",
    response_model=ApiResponse[IngredientResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Thêm nguyên liệu vào tủ",
)
async def createIngredient(
    request: IngredientCreateRequest,
    currentUser: CurrentUser,
    service: IngredientServiceDep,
):
    ingredient = await service.createIngredient(userId=currentUser.id, request=request)
    return ApiResponse.ok(
        IngredientResponse.model_validate(ingredient),
        PantrySuccess.INGREDIENT_CREATED,
    )


@router.get(
    "",
    response_model=ApiResponse[list[IngredientResponse]],
    summary="Danh sách nguyên liệu trong tủ",
)
async def getAllIngredients(
    currentUser: CurrentUser,
    service: IngredientServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    category: Annotated[IngredientCategory | None, Query()] = None,
    freshness: Annotated[IngredientFreshness | None, Query()] = None,
    expiringInDays: Annotated[int, Query(ge=1, le=365)] = 3,
    keyword: Annotated[str | None, Query(max_length=255)] = None,
):
    ingredients = await service.getAllIngredients(
        userId=currentUser.id,
        offset=offset,
        limit=limit,
        category=category,
        freshness=freshness,
        expiringInDays=expiringInDays,
        keyword=keyword,
    )
    return ApiResponse.ok(
        [IngredientResponse.model_validate(item) for item in ingredients]
    )


@router.get(
    "/{ingredientId}",
    response_model=ApiResponse[IngredientResponse],
    summary="Chi tiết một nguyên liệu",
)
async def getIngredientById(
    ingredientId: int,
    currentUser: CurrentUser,
    service: IngredientServiceDep,
):
    ingredient = await service.getIngredientById(
        ingredientId=ingredientId, userId=currentUser.id
    )
    return ApiResponse.ok(IngredientResponse.model_validate(ingredient))


@router.patch(
    "/{ingredientId}",
    response_model=ApiResponse[IngredientResponse],
    summary="Sửa nguyên liệu",
)
async def updateIngredient(
    ingredientId: int,
    request: IngredientUpdateRequest,
    currentUser: CurrentUser,
    service: IngredientServiceDep,
):
    ingredient = await service.updateIngredient(
        ingredientId=ingredientId, userId=currentUser.id, request=request
    )
    return ApiResponse.ok(
        IngredientResponse.model_validate(ingredient),
        PantrySuccess.INGREDIENT_UPDATED,
    )


@router.delete(
    "/{ingredientId}",
    response_model=ApiResponse[None],
    summary="Xoá nguyên liệu",
)
async def deleteIngredient(
    ingredientId: int,
    currentUser: CurrentUser,
    service: IngredientServiceDep,
):
    await service.deleteIngredient(ingredientId=ingredientId, userId=currentUser.id)
    return ApiResponse.ok(None, PantrySuccess.INGREDIENT_DELETED)
