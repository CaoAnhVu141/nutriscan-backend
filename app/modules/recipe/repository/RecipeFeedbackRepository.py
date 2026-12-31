from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.common.dependency import DbSession
from app.modules.recipe.entity.Recipe import Recipe
from app.modules.recipe.entity.RecipeFeedback import RecipeFeedback


class RecipeFeedbackRepository:
    def __init__(self, db: DbSession) -> None:
        self.db = db

    async def findByRecipeAndUser(self, recipeId: int, userId: int) -> RecipeFeedback | None:
        result = await self.db.execute(select(RecipeFeedback).where(RecipeFeedback.recipeId == recipeId, RecipeFeedback.userId == userId))
        return result.scalar_one_or_none()

    async def findRecentByUser(self, userId: int, limit: int = 20) -> list[RecipeFeedback]:
        stmt = (select(RecipeFeedback)
                .options(selectinload(RecipeFeedback.recipe).selectinload(Recipe.ingredients))
                .where(RecipeFeedback.userId == userId)
                .order_by(RecipeFeedback.updatedAt.desc(), RecipeFeedback.id.desc())
                .limit(limit))
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def save(self, feedback: RecipeFeedback) -> RecipeFeedback:
        self.db.add(feedback)
        await self.db.flush()
        await self.db.refresh(feedback)
        return feedback


RecipeFeedbackRepositoryDep = Annotated[RecipeFeedbackRepository, Depends(RecipeFeedbackRepository)]
