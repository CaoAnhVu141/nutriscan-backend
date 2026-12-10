
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select

from app.common.dependency import DbSession
from app.modules.pantry.entity.Ingredient import Ingredient


class IngredientRepository:

    def __init__(self, db: DbSession) -> None:
        self.db = db

    async def findByIdAndUserId(
        self,
        ingredientId: int,
        userId: int,
    ) -> Ingredient | None:

        stmt = select(Ingredient).where(
            Ingredient.id == ingredientId,
            Ingredient.userId == userId,
        )

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    async def findAllByUserId(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Ingredient]:

        stmt = (
            select(Ingredient)
            .where(Ingredient.userId == userId)
            .order_by(
                Ingredient.expiryDate.asc(),
                Ingredient.id.asc(),
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.db.execute(stmt)

        return list(result.scalars().all())

    async def save(self, ingredient: Ingredient) -> Ingredient:

        self.db.add(ingredient)

        await self.db.flush()
        await self.db.refresh(ingredient)

        return ingredient

    async def update(self, ingredient: Ingredient) -> Ingredient:

        await self.db.flush()
        await self.db.refresh(ingredient)

        return ingredient

    async def delete(self, ingredient: Ingredient) -> None:

        await self.db.delete(ingredient)
        await self.db.flush()


IngredientRepositoryDep = Annotated[
    IngredientRepository,
    Depends(IngredientRepository),
]
