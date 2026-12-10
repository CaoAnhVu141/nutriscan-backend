
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.modules.pantry.dto.IngredientCreateRequest import IngredientCreateRequest
from app.modules.pantry.dto.IngredientUpdateRequest import IngredientUpdateRequest
from app.modules.pantry.entity.Ingredient import Ingredient
from app.modules.pantry.repository.IngredientRepository import (
    IngredientRepositoryDep,
)


class IngredientService:

    def __init__(
        self,
        ingredientRepository: IngredientRepositoryDep,
    ) -> None:
        self.ingredientRepository = ingredientRepository

    async def createIngredient(
        self,
        userId: int,
        request: IngredientCreateRequest,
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
    ) -> list[Ingredient]:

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

        return await self.ingredientRepository.findAllByUserId(
            userId=userId,
            offset=offset,
            limit=limit,
        )

    async def getIngredientById(
        self,
        ingredientId: int,
        userId: int,
    ) -> Ingredient:

        ingredient = await self.ingredientRepository.findByIdAndUserId(
            ingredientId=ingredientId,
            userId=userId,
        )

        if ingredient is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy nguyên liệu",
            )

        return ingredient

    async def updateIngredient(
        self,
        ingredientId: int,
        userId: int,
        request: IngredientUpdateRequest,
    ) -> Ingredient:

        ingredient = await self.getIngredientById(
            ingredientId=ingredientId,
            userId=userId,
        )

        updateData = request.model_dump(exclude_unset=True)

        if not updateData:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Không có dữ liệu để cập nhật",
            )

        for field, value in updateData.items():

            if field == "category" and value is not None:
                value = value.value

            setattr(ingredient, field, value)

        return await self.ingredientRepository.update(ingredient)

    async def deleteIngredient(
        self,
        ingredientId: int,
        userId: int,
    ) -> None:

        ingredient = await self.getIngredientById(
            ingredientId=ingredientId,
            userId=userId,
        )

        await self.ingredientRepository.delete(ingredient)


IngredientServiceDep = Annotated[
    IngredientService,
    Depends(IngredientService),
]
