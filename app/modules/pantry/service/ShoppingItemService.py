from typing import Annotated

from fastapi import Depends

from app.common.exception.base import BadRequestError, NotFoundError
from app.modules.pantry.dto.ShoppingItemCreateRequest import ShoppingItemCreateRequest
from app.modules.pantry.dto.ShoppingItemUpdateRequest import ShoppingItemUpdateRequest
from app.modules.pantry.entity.ShoppingItem import ShoppingItem
from app.modules.pantry.enums.PantryError import PantryError
from app.modules.pantry.repository.ShoppingItemRepository import (
    ShoppingItemRepositoryDep,
)


class ShoppingItemService:

    def __init__(self, shoppingItemRepository: ShoppingItemRepositoryDep) -> None:
        self.shoppingItemRepository = shoppingItemRepository

    async def createShoppingItem(
        self,
        userId: int,
        request: ShoppingItemCreateRequest,
    ) -> ShoppingItem:
        shoppingItem = ShoppingItem(
            userId=userId,
            name=request.name,
            quantity=request.quantity,
            unit=request.unit,
            status=request.status.value,
        )
        return await self.shoppingItemRepository.save(shoppingItem)

    async def getAllShoppingItems(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
    ) -> list[ShoppingItem]:
        return await self.shoppingItemRepository.findAllByUserId(
            userId=userId, offset=offset, limit=limit
        )

    async def getShoppingItemById(
        self,
        shoppingItemId: int,
        userId: int,
    ) -> ShoppingItem:
        shoppingItem = await self.shoppingItemRepository.findByIdAndUserId(
            shoppingItemId=shoppingItemId, userId=userId
        )

        if shoppingItem is None:
            raise NotFoundError(PantryError.SHOPPING_ITEM_NOT_FOUND)

        return shoppingItem

    async def updateShoppingItem(
        self,
        shoppingItemId: int,
        userId: int,
        request: ShoppingItemUpdateRequest,
    ) -> ShoppingItem:
        shoppingItem = await self.getShoppingItemById(
            shoppingItemId=shoppingItemId, userId=userId
        )

        updateData = request.model_dump(exclude_unset=True)

        if not updateData:
            raise BadRequestError(PantryError.NO_UPDATE_DATA)

        for field, value in updateData.items():
            if field == "status" and value is not None:
                value = value.value
            setattr(shoppingItem, field, value)

        return await self.shoppingItemRepository.update(shoppingItem)

    async def deleteShoppingItem(self, shoppingItemId: int, userId: int) -> None:
        shoppingItem = await self.getShoppingItemById(
            shoppingItemId=shoppingItemId, userId=userId
        )
        await self.shoppingItemRepository.delete(shoppingItem)


ShoppingItemServiceDep = Annotated[ShoppingItemService, Depends(ShoppingItemService)]
