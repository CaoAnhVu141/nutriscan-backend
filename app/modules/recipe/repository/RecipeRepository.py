from typing import Annotated

from fastapi import Depends
from sqlalchemy import select

from app.common.dependency import DbSession
from app.modules.recipe.entity.Recipe import Recipe


class RecipeRepository:

    def __init__(self, db: DbSession) -> None:
        self.db = db

    async def findByIdAndUserId(self, recipeId: int, userId: int) -> Recipe | None:
        stmt = select(Recipe).where(
            Recipe.id == recipeId,
            Recipe.userId == userId,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def findAllByUserId(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
        favoriteOnly: bool = False,
    ) -> list[Recipe]:
        stmt = select(Recipe).where(Recipe.userId == userId)

        if favoriteOnly:
            stmt = stmt.where(Recipe.isFavorite.is_(True))

        stmt = stmt.order_by(Recipe.id.desc()).offset(offset).limit(limit)

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def saveAll(self, recipes: list[Recipe]) -> list[Recipe]:
        self.db.add_all(recipes)
        await self.db.flush()

        for recipe in recipes:
            await self.db.refresh(recipe)

        return recipes

    async def update(self, recipe: Recipe) -> Recipe:
        await self.db.flush()
        await self.db.refresh(recipe)
        return recipe

    async def updateAll(self, recipes: list[Recipe]) -> list[Recipe]:
        await self.db.flush()
        for recipe in recipes:
            await self.db.refresh(recipe)
        return recipes

    async def delete(self, recipe: Recipe) -> None:
        await self.db.delete(recipe)
        await self.db.flush()


RecipeRepositoryDep = Annotated[RecipeRepository, Depends(RecipeRepository)]
