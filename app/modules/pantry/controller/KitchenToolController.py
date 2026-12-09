
from typing import Annotated

from fastapi import APIRouter, Query, status

from app.modules.pantry.dto.KitchenToolCreateRequest import (
    KitchenToolCreateRequest,
)
from app.modules.pantry.dto.KitchenToolResponse import (
    KitchenToolResponse,
)
from app.modules.pantry.dto.KitchenToolUpdateRequest import (
    KitchenToolUpdateRequest,
)
from app.modules.pantry.service.KitchenToolService import (
    KitchenToolServiceDep,
)

from app.modules.auth.dependency.CurrentUser import CurrentUser


router = APIRouter(
    prefix="/pantry/kitchen-tools",
    tags=["Pantry - Kitchen Tools"],
)


@router.post(
    "",
    response_model=KitchenToolResponse,
    status_code=status.HTTP_201_CREATED,
)
async def createKitchenTool(
    request: KitchenToolCreateRequest,
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
):
    return await service.createKitchenTool(
        userId=currentUser.id,
        request=request,
    )


@router.get(
    "",
    response_model=list[KitchenToolResponse],
    status_code=status.HTTP_200_OK,
)
async def getAllKitchenTools(
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return await service.getAllKitchenTools(
        userId=currentUser.id,
        offset=offset,
        limit=limit,
    )


@router.get(
    "/{kitchenToolId}",
    response_model=KitchenToolResponse,
    status_code=status.HTTP_200_OK,
)
async def getKitchenToolById(
    kitchenToolId: int,
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
):
    return await service.getKitchenToolById(
        kitchenToolId=kitchenToolId,
        userId=currentUser.id,
    )


@router.patch(
    "/{kitchenToolId}",
    response_model=KitchenToolResponse,
    status_code=status.HTTP_200_OK,
)
async def updateKitchenTool(
    kitchenToolId: int,
    request: KitchenToolUpdateRequest,
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
):
    return await service.updateKitchenTool(
        kitchenToolId=kitchenToolId,
        userId=currentUser.id,
        request=request,
    )


@router.delete(
    "/{kitchenToolId}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def deleteKitchenTool(
    kitchenToolId: int,
    currentUser: CurrentUser,
    service: KitchenToolServiceDep,
):
    await service.deleteKitchenTool(
        kitchenToolId=kitchenToolId,
        userId=currentUser.id,
    )

    return None
