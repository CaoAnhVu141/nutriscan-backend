
from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, select

from app.common.dependency import DbSession
from app.modules.pantry.entity.ShoppingItem import ShoppingItem


class ShoppingItemRepository:

    def __init__(self, db: DbSession) -> None:
        self.db = db

    async def findByIdAndUserId(
        self,
        shoppingItemId: int,
        userId: int,
    ) -> ShoppingItem | None:

        stmt = select(ShoppingItem).where(
            ShoppingItem.id == shoppingItemId,
            ShoppingItem.userId == userId,
        )

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    async def findAllByUserId(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
    ) -> list[ShoppingItem]:

        stmt = (
            select(ShoppingItem)
            .where(ShoppingItem.userId == userId)
            .order_by(
                ShoppingItem.createdAt.desc(),
                ShoppingItem.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.db.execute(stmt)

        return list(result.scalars().all())


    async def countByUserId(
        self,
        userId: int,
        itemStatus: str | None = None,
    ) -> int:
        stmt = (
            select(func.count())
            .select_from(ShoppingItem)
            .where(ShoppingItem.userId == userId)
        )

        if itemStatus is not None:
            stmt = stmt.where(ShoppingItem.status == itemStatus)

        return int((await self.db.execute(stmt)).scalar() or 0)

    async def save(
        self,
        shoppingItem: ShoppingItem,
    ) -> ShoppingItem:

        self.db.add(shoppingItem)

        await self.db.flush()
        await self.db.refresh(shoppingItem)

        return shoppingItem

    async def update(
        self,
        shoppingItem: ShoppingItem,
    ) -> ShoppingItem:

        await self.db.flush()
        await self.db.refresh(shoppingItem)

        return shoppingItem

    async def delete(
        self,
        shoppingItem: ShoppingItem,
    ) -> None:

        await self.db.delete(shoppingItem)
        await self.db.flush()


ShoppingItemRepositoryDep = Annotated[
    ShoppingItemRepository,
    Depends(ShoppingItemRepository),
]
