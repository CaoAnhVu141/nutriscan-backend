from typing import Annotated

from fastapi import APIRouter, Query, status

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.pantry.dto.KitchenToolCreateRequest import KitchenToolCreateRequest
from app.modules.pantry.dto.KitchenToolResponse import KitchenToolResponse
from app.modules.pantry.dto.KitchenToolUpdateRequest import KitchenToolUpdateRequest
from app.modules.pantry.enums.PantrySuccess import PantrySuccess
from app.modules.pantry.service.KitchenToolService import KitchenToolServiceDep

router = APIRouter(prefix="/pantry/kitchen-tools", tags=["Pantry - Kitchen Tools"])


@router.post(
    "",
    response_model=ApiResponse[KitchenToolResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Thêm dụng cụ nhà bếp",
)
async def createKitchenTool(
    request: KitchenToolCreateRequest,
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
):
    kitchenTool = await service.createKitchenTool(
        userId=currentUser.id, request=request
    )
    return ApiResponse.ok(
        KitchenToolResponse.model_validate(kitchenTool),
        PantrySuccess.KITCHEN_TOOL_CREATED,
    )


@router.get(
    "",
    response_model=ApiResponse[list[KitchenToolResponse]],
    summary="Danh sách dụng cụ nhà bếp",
)
async def getAllKitchenTools(
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    kitchenTools = await service.getAllKitchenTools(
        userId=currentUser.id, offset=offset, limit=limit
    )
    return ApiResponse.ok(
        [KitchenToolResponse.model_validate(item) for item in kitchenTools]
    )


@router.get(
    "/{kitchenToolId}",
    response_model=ApiResponse[KitchenToolResponse],
    summary="Chi tiết một dụng cụ",
)
async def getKitchenToolById(
    kitchenToolId: int,
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
):
    kitchenTool = await service.getKitchenToolById(
        kitchenToolId=kitchenToolId, userId=currentUser.id
    )
    return ApiResponse.ok(KitchenToolResponse.model_validate(kitchenTool))


@router.patch(
    "/{kitchenToolId}",
    response_model=ApiResponse[KitchenToolResponse],
    summary="Cập nhật dụng cụ",
)
async def updateKitchenTool(
    kitchenToolId: int,
    request: KitchenToolUpdateRequest,
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
):
    kitchenTool = await service.updateKitchenTool(
        kitchenToolId=kitchenToolId, userId=currentUser.id, request=request
    )
    return ApiResponse.ok(
        KitchenToolResponse.model_validate(kitchenTool),
        PantrySuccess.KITCHEN_TOOL_UPDATED,
    )


@router.delete(
    "/{kitchenToolId}",
    response_model=ApiResponse[None],
    summary="Xoá dụng cụ",
)
async def deleteKitchenTool(
    kitchenToolId: int,
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
):
    await service.deleteKitchenTool(
        kitchenToolId=kitchenToolId, userId=currentUser.id
    )
    return ApiResponse.ok(None, PantrySuccess.KITCHEN_TOOL_DELETED)
