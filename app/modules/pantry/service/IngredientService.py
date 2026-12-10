from typing import Annotated

from fastapi import Depends

from app.common.exception.base import BadRequestError, NotFoundError
from app.modules.pantry.dto.IngredientCreateRequest import IngredientCreateRequest
from app.modules.pantry.dto.IngredientUpdateRequest import IngredientUpdateRequest
from app.modules.pantry.entity.Ingredient import Ingredient
from app.modules.pantry.enums.PantryError import PantryError
from app.modules.pantry.repository.IngredientRepository import IngredientRepositoryDep
from app.modules.pantry.enums.IngredientCategory import IngredientCategory
from app.modules.pantry.enums.IngredientFreshness import IngredientFreshness

class IngredientService:

    def __init__(self, ingredientRepository: IngredientRepositoryDep) -> None:
        self.ingredientRepository = ingredientRepository

    async def createIngredient(
        self, userId: int, request: IngredientCreateRequest
    ) -> Ingredient:
        ingredient = Ingredient(
            userId=userId,
            name=request.name,
            quantity=request.quantity,
            unit=request.unit,
            expiryDate=request.expiryDate,
            category=request.category.value,
        )
        return await self.ingredientRepository.save(ingredient)

    async def getAllIngredients(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
        category: IngredientCategory | None = None,
        freshness: IngredientFreshness | None = None,
        expiringInDays: int = 3,
        keyword: str | None = None,
    ) -> list[Ingredient]:
        # offset/limit đã được Query(ge=..., le=...) ở controller chặn,
        # không kiểm tra lại ở đây nữa
            return await self.ingredientRepository.findAllByUserId(
            userId=userId,
            offset=offset,
            limit=limit,
            category=category.value if category is not None else None,
            freshness=freshness,
            expiringInDays=expiringInDays,
            keyword=keyword,
        )

    async def getIngredientById(self, ingredientId: int, userId: int) -> Ingredient:
        ingredient = await self.ingredientRepository.findByIdAndUserId(
            ingredientId=ingredientId, userId=userId
        )
        if ingredient is None:
            raise NotFoundError(PantryError.INGREDIENT_NOT_FOUND)
        return ingredient

    async def updateIngredient(
        self, ingredientId: int, userId: int, request: IngredientUpdateRequest
    ) -> Ingredient:
        ingredient = await self.getIngredientById(
            ingredientId=ingredientId, userId=userId
        )

        updateData = request.model_dump(exclude_unset=True)
        if not updateData:
            raise BadRequestError(PantryError.NO_UPDATE_DATA)

        for field, value in updateData.items():
            if field == "category" and value is not None:
                value = value.value
            setattr(ingredient, field, value)

        return await self.ingredientRepository.update(ingredient)

    async def deleteIngredient(self, ingredientId: int, userId: int) -> None:
        ingredient = await self.getIngredientById(
            ingredientId=ingredientId, userId=userId
        )
        await self.ingredientRepository.delete(ingredient)


IngredientServiceDep = Annotated[IngredientService, Depends(IngredientService)]
