
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select

from app.common.dependency import DbSession
from app.modules.pantry.entity.KitchenTool import KitchenTool
from sqlalchemy import func, select


class KitchenToolRepository:

    def __init__(self, db: DbSession) -> None:
        self.db = db

    async def findByIdAndUserId(
        self,
        kitchenToolId: int,
        userId: int,
    ) -> KitchenTool | None:

        stmt = select(KitchenTool).where(
            KitchenTool.id == kitchenToolId,
            KitchenTool.userId == userId,
        )

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    async def findAllByUserId(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
    ) -> list[KitchenTool]:

        stmt = (
            select(KitchenTool)
            .where(KitchenTool.userId == userId)
            .order_by(
                KitchenTool.createdAt.desc(),
                KitchenTool.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.db.execute(stmt)

        return list(result.scalars().all())

    async def countByUserId(self, userId: int) -> int:
        stmt = (
            select(func.count())
            .select_from(KitchenTool)
            .where(KitchenTool.userId == userId)
        )
        return int((await self.db.execute(stmt)).scalar() or 0)

    async def save(
        self,
        kitchenTool: KitchenTool,
    ) -> KitchenTool:

        self.db.add(kitchenTool)

        await self.db.flush()
        await self.db.refresh(kitchenTool)

        return kitchenTool

    async def update(
        self,
        kitchenTool: KitchenTool,
    ) -> KitchenTool:

        await self.db.flush()
        await self.db.refresh(kitchenTool)

        return kitchenTool

    async def delete(
        self,
        kitchenTool: KitchenTool,
    ) -> None:

        await self.db.delete(kitchenTool)
        await self.db.flush()


KitchenToolRepositoryDep = Annotated[
    KitchenToolRepository,
    Depends(KitchenToolRepository),
]
