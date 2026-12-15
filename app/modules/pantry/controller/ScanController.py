from typing import Annotated

from fastapi import APIRouter, File, UploadFile, status

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.pantry.dto.DetectedIngredient import ScanResultResponse
from app.modules.pantry.dto.IngredientBulkCreateRequest import (
    IngredientBulkCreateRequest,
)
from app.modules.pantry.dto.IngredientResponse import IngredientResponse
from app.modules.pantry.enums.PantrySuccess import PantrySuccess
from app.modules.pantry.service.ScanService import ScanServiceDep

router = APIRouter(prefix="/pantry", tags=["Pantry - Scan"])


@router.post(
    "/scan",
    response_model=ApiResponse[ScanResultResponse],
    summary="Quét ảnh nhận diện nguyên liệu",
)
async def scanIngredients(
    currentUser: CurrentUser,
    service: ScanServiceDep,
    image: Annotated[UploadFile, File(description="Ảnh tủ lạnh hoặc nguyên liệu")],
):
    result = await service.scanImage(image)
    return ApiResponse.ok(result, PantrySuccess.INGREDIENTS_SCANNED)


@router.post(
    "/ingredients/bulk",
    response_model=ApiResponse[list[IngredientResponse]],
    status_code=status.HTTP_201_CREATED,
    summary="Thêm nhiều nguyên liệu cùng lúc",
)
async def createIngredientsBulk(
    request: IngredientBulkCreateRequest,
    currentUser: CurrentUser,
    service: ScanServiceDep,
):
    ingredients = await service.createIngredientsBulk(
        userId=currentUser.id, request=request
    )
    return ApiResponse.ok(
        [IngredientResponse.model_validate(item) for item in ingredients],
        PantrySuccess.INGREDIENTS_BULK_CREATED,
    )
