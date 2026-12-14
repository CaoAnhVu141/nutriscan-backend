from datetime import date
from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, select

from app.common.dependency import DbSession
from app.modules.nutrition.entity.MealLog import MealLog


class MealLogRepository:

    def __init__(self, db: DbSession) -> None:
        self.db = db

    async def findByIdAndUserId(self, mealLogId: int, userId: int) -> MealLog | None:
        stmt = select(MealLog).where(
            MealLog.id == mealLogId,
            MealLog.userId == userId,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def findAllByUserIdAndDate(
        self,
        userId: int,
        logDate: date,
    ) -> list[MealLog]:
        stmt = (
            select(MealLog)
            .where(MealLog.userId == userId, MealLog.logDate == logDate)
            .order_by(MealLog.id.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def sumCaloriesByDateRange(
        self,
        userId: int,
        startDate: date,
        endDate: date,
    ) -> dict[date, float]:
        stmt = (
            select(MealLog.logDate, func.coalesce(func.sum(MealLog.caloriesKcal), 0))
            .where(
                MealLog.userId == userId,
                MealLog.logDate >= startDate,
                MealLog.logDate <= endDate,
            )
            .group_by(MealLog.logDate)
        )
        result = await self.db.execute(stmt)
        return {row[0]: float(row[1]) for row in result.all()}

    async def save(self, mealLog: MealLog) -> MealLog:
        self.db.add(mealLog)
        await self.db.flush()
        await self.db.refresh(mealLog)
        return mealLog

    async def update(self, mealLog: MealLog) -> MealLog:
        await self.db.flush()
        await self.db.refresh(mealLog)
        return mealLog

    async def delete(self, mealLog: MealLog) -> None:
        await self.db.delete(mealLog)
        await self.db.flush()


MealLogRepositoryDep = Annotated[MealLogRepository, Depends(MealLogRepository)]
