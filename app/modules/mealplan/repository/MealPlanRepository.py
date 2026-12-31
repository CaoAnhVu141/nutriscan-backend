from typing import Annotated

from fastapi import Depends
from sqlalchemy import select

from app.common.dependency import DbSession
from app.modules.mealplan.entity.MealPlan import MealPlan


class MealPlanRepository:
    def __init__(self, db: DbSession) -> None:
        self.db = db

    async def latest(self, userId: int) -> MealPlan | None:
        stmt = select(MealPlan).where(MealPlan.userId == userId).order_by(MealPlan.id.desc()).limit(1)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get(self, planId: int, userId: int) -> MealPlan | None:
        stmt = select(MealPlan).where(MealPlan.id == planId, MealPlan.userId == userId)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def save(self, plan: MealPlan) -> MealPlan:
        self.db.add(plan)
        await self.db.flush()
        await self.db.refresh(plan)
        return plan

    async def update(self, plan: MealPlan) -> MealPlan:
        await self.db.flush()
        await self.db.refresh(plan)
        return plan

    async def delete(self, plan: MealPlan) -> None:
        await self.db.delete(plan)
        await self.db.flush()


MealPlanRepositoryDep = Annotated[MealPlanRepository, Depends(MealPlanRepository)]
