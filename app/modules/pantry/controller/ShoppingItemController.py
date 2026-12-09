
from typing import Annotated

from fastapi import APIRouter, Query, status

from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.pantry.dto.ShoppingItemCreateRequest import ShoppingItemCreateRequest
from app.modules.pantry.dto.ShoppingItemResponse import ShoppingItemResponse
from app.modules.pantry.dto.ShoppingItemUpdateRequest import ShoppingItemUpdateRequest
from app.modules.pantry.service.ShoppingItemService import ShoppingItemServiceDep


router = APIRouter(
    prefix="/pantry/shopping-items",
    tags=["Pantry - Shopping Items"],
)


@router.post(
    "",
    response_model=ShoppingItemResponse,
    status_code=status.HTTP_201_CREATED,
)
async def createShoppingItem(
    request: ShoppingItemCreateRequest,
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
):
    return await service.createShoppingItem(
        userId=currentUser.id,
        request=request,
    )


@router.get(
    "",
    response_model=list[ShoppingItemResponse],
    status_code=status.HTTP_200_OK,
)
async def getAllShoppingItems(
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return await service.getAllShoppingItems(
        userId=currentUser.id,
        offset=offset,
        limit=limit,
    )


@router.get(
    "/{shoppingItemId}",
    response_model=ShoppingItemResponse,
    status_code=status.HTTP_200_OK,
)
async def getShoppingItemById(
    shoppingItemId: int,
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
):
    return await service.getShoppingItemById(
        shoppingItemId=shoppingItemId,
        userId=currentUser.id,
    )


@router.patch(
    "/{shoppingItemId}",
    response_model=ShoppingItemResponse,
    status_code=status.HTTP_200_OK,
)
async def updateShoppingItem(
    shoppingItemId: int,
    request: ShoppingItemUpdateRequest,
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
):
    return await service.updateShoppingItem(
        shoppingItemId=shoppingItemId,
        userId=currentUser.id,
        request=request,
    )


@router.delete(
    "/{shoppingItemId}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def deleteShoppingItem(
    shoppingItemId: int,
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
):
    await service.deleteShoppingItem(
        shoppingItemId=shoppingItemId,
        userId=currentUser.id,
    )
    return None
