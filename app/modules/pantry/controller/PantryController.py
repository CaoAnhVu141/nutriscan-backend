from typing import Annotated

from fastapi import APIRouter, Query

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.pantry.dto.PantrySummaryResponse import PantrySummaryResponse
from app.modules.pantry.service.PantrySummaryService import PantrySummaryServiceDep

router = APIRouter(prefix="/pantry", tags=["Pantry - Summary"])


@router.get(
    "/summary",
    response_model=ApiResponse[PantrySummaryResponse],
    summary="Tổng quan tủ nguyên liệu",
)
async def getPantrySummary(
    currentUser: CurrentUser,
    service: PantrySummaryServiceDep,
    expiringInDays: Annotated[int, Query(ge=1, le=365)] = 3,
):
    summary = await service.getPantrySummary(
        userId=currentUser.id,
        expiringInDays=expiringInDays,
    )
    return ApiResponse.ok(summary)
