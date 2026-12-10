from typing import Annotated

from fastapi import APIRouter, Query, status

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.pantry.dto.ShoppingItemCreateRequest import ShoppingItemCreateRequest
from app.modules.pantry.dto.ShoppingItemResponse import ShoppingItemResponse
from app.modules.pantry.dto.ShoppingItemUpdateRequest import ShoppingItemUpdateRequest
from app.modules.pantry.enums.PantrySuccess import PantrySuccess
from app.modules.pantry.service.ShoppingItemService import ShoppingItemServiceDep

router = APIRouter(prefix="/pantry/shopping-items", tags=["Pantry - Shopping Items"])


@router.post(
    "",
    response_model=ApiResponse[ShoppingItemResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Thêm sản phẩm vào danh sách cần mua",
)
async def createShoppingItem(
    request: ShoppingItemCreateRequest,
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
):
    shoppingItem = await service.createShoppingItem(
        userId=currentUser.id, request=request
    )
    return ApiResponse.ok(
        ShoppingItemResponse.model_validate(shoppingItem),
        PantrySuccess.SHOPPING_ITEM_CREATED,
    )


@router.get(
    "",
    response_model=ApiResponse[list[ShoppingItemResponse]],
    summary="Danh sách cần mua",
)
async def getAllShoppingItems(
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    shoppingItems = await service.getAllShoppingItems(
        userId=currentUser.id, offset=offset, limit=limit
    )
    return ApiResponse.ok(
        [ShoppingItemResponse.model_validate(item) for item in shoppingItems]
    )


@router.get(
    "/{shoppingItemId}",
    response_model=ApiResponse[ShoppingItemResponse],
    summary="Chi tiết một sản phẩm cần mua",
)
async def getShoppingItemById(
    shoppingItemId: int,
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
):
    shoppingItem = await service.getShoppingItemById(
        shoppingItemId=shoppingItemId, userId=currentUser.id
    )
    return ApiResponse.ok(ShoppingItemResponse.model_validate(shoppingItem))


@router.patch(
    "/{shoppingItemId}",
    response_model=ApiResponse[ShoppingItemResponse],
    summary="Cập nhật sản phẩm cần mua",
)
async def updateShoppingItem(
    shoppingItemId: int,
    request: ShoppingItemUpdateRequest,
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
):
    shoppingItem = await service.updateShoppingItem(
        shoppingItemId=shoppingItemId, userId=currentUser.id, request=request
    )
    return ApiResponse.ok(
        ShoppingItemResponse.model_validate(shoppingItem),
        PantrySuccess.SHOPPING_ITEM_UPDATED,
    )


@router.delete(
    "/{shoppingItemId}",
    response_model=ApiResponse[None],
    summary="Xoá sản phẩm khỏi danh sách cần mua",
)
async def deleteShoppingItem(
    shoppingItemId: int,
    currentUser: CurrentUser,
    service: ShoppingItemServiceDep,
):
    await service.deleteShoppingItem(
        shoppingItemId=shoppingItemId, userId=currentUser.id
    )
    return ApiResponse.ok(None, PantrySuccess.SHOPPING_ITEM_DELETED)
