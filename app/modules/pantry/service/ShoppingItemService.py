
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.modules.pantry.dto.ShoppingItemCreateRequest import (
    ShoppingItemCreateRequest,
)
from app.modules.pantry.dto.ShoppingItemUpdateRequest import (
    ShoppingItemUpdateRequest,
)
from app.modules.pantry.entity.ShoppingItem import ShoppingItem
from app.modules.pantry.repository.ShoppingItemRepository import (
    ShoppingItemRepositoryDep,
)


class ShoppingItemService:

    def __init__(
        self,
        shoppingItemRepository: ShoppingItemRepositoryDep,
    ) -> None:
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

        if offset < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Offset không được nhỏ hơn 0",
            )

        if limit < 1 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Limit phải nằm trong khoảng từ 1 đến 100",
            )

        return await self.shoppingItemRepository.findAllByUserId(
            userId=userId,
            offset=offset,
            limit=limit,
        )

    async def getShoppingItemById(
        self,
        shoppingItemId: int,
        userId: int,
    ) -> ShoppingItem:

        shoppingItem = (
            await self.shoppingItemRepository.findByIdAndUserId(
                shoppingItemId=shoppingItemId,
                userId=userId,
            )
        )

        if shoppingItem is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy sản phẩm trong danh sách cần mua",
            )

        return shoppingItem

    async def updateShoppingItem(
        self,
        shoppingItemId: int,
        userId: int,
        request: ShoppingItemUpdateRequest,
    ) -> ShoppingItem:

        shoppingItem = await self.getShoppingItemById(
            shoppingItemId=shoppingItemId,
            userId=userId,
        )

        updateData = request.model_dump(exclude_unset=True)

        if not updateData:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Không có dữ liệu để cập nhật",
            )

        for field, value in updateData.items():

            if field == "status":
                value = value.value

            setattr(shoppingItem, field, value)

        return await self.shoppingItemRepository.update(shoppingItem)

    async def deleteShoppingItem(
        self,
        shoppingItemId: int,
        userId: int,
    ) -> None:

        shoppingItem = await self.getShoppingItemById(
            shoppingItemId=shoppingItemId,
            userId=userId,
        )

        await self.shoppingItemRepository.delete(shoppingItem)


ShoppingItemServiceDep = Annotated[
    ShoppingItemService,
    Depends(ShoppingItemService),
]
