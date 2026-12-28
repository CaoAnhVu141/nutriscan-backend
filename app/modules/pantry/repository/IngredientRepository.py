from datetime import date, timedelta
from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, select

from app.common.dependency import DbSession
from app.modules.pantry.entity.Ingredient import Ingredient
from app.modules.pantry.enums.IngredientFreshness import IngredientFreshness


class IngredientRepository:

    def __init__(self, db: DbSession) -> None:
        self.db = db

    def buildFreshnessCondition(
        self,
        freshness: IngredientFreshness,
        expiringInDays: int,
    ):
        """Dịch tình trạng hạn dùng thành điều kiện WHERE trên expiry_date."""
        today = date.today()
        threshold = today + timedelta(days=expiringInDays)

        if freshness is IngredientFreshness.EXPIRED:
            return Ingredient.expiryDate < today

        if freshness is IngredientFreshness.EXPIRING_SOON:
            return Ingredient.expiryDate.between(today, threshold)

        return Ingredient.expiryDate > threshold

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

    async def findByIdAndUserIdForUpdate(
        self, ingredientId: int, userId: int
    ) -> Ingredient | None:
        stmt = (
            select(Ingredient)
            .where(Ingredient.id == ingredientId, Ingredient.userId == userId)
            .with_for_update()
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def findConsumableByUserId(
        self, userId: int, *, forUpdate: bool = False
    ) -> list[Ingredient]:
        stmt = (
            select(Ingredient)
            .where(
                Ingredient.userId == userId,
                Ingredient.expiryDate >= date.today(),
                Ingredient.quantity > 0,
            )
            .order_by(Ingredient.expiryDate.asc(), Ingredient.id.asc())
        )
        if forUpdate:
            stmt = stmt.with_for_update()
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def findAllByUserId(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
        category: str | None = None,
        freshness: IngredientFreshness | None = None,
        expiringInDays: int = 3,
        keyword: str | None = None,
    ) -> list[Ingredient]:
        stmt = select(Ingredient).where(Ingredient.userId == userId)

        if category is not None:
            stmt = stmt.where(Ingredient.category == category)

        if freshness is not None:
            stmt = stmt.where(
                self.buildFreshnessCondition(freshness, expiringInDays)
            )

        if keyword:
            stmt = stmt.where(Ingredient.name.ilike(f"%{keyword}%"))

        stmt = (
            stmt.order_by(Ingredient.expiryDate.asc(), Ingredient.id.asc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def countByUserId(self, userId: int) -> int:
        stmt = (
            select(func.count())
            .select_from(Ingredient)
            .where(Ingredient.userId == userId)
        )
        return int((await self.db.execute(stmt)).scalar() or 0)

    async def countByFreshness(
        self,
        userId: int,
        freshness: IngredientFreshness,
        expiringInDays: int = 3,
    ) -> int:
        stmt = (
            select(func.count())
            .select_from(Ingredient)
            .where(
                Ingredient.userId == userId,
                self.buildFreshnessCondition(freshness, expiringInDays),
            )
        )
        return int((await self.db.execute(stmt)).scalar() or 0)

    async def countGroupByCategory(self, userId: int) -> dict[str, int]:
        stmt = (
            select(Ingredient.category, func.count())
            .where(Ingredient.userId == userId)
            .group_by(Ingredient.category)
        )
        result = await self.db.execute(stmt)
        return {row[0]: int(row[1]) for row in result.all()}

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
