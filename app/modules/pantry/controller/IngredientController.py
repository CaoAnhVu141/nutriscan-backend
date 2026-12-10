
from typing import Annotated

from fastapi import APIRouter, Query, status

from app.modules.pantry.dto.IngredientCreateRequest import IngredientCreateRequest
from app.modules.pantry.dto.IngredientResponse import IngredientResponse
from app.modules.pantry.dto.IngredientUpdateRequest import IngredientUpdateRequest
from app.modules.pantry.service.IngredientService import IngredientServiceDep

from app.modules.auth.dependency.CurrentUser import CurrentUser


router = APIRouter(
    prefix="/pantry/ingredients",
    tags=["Pantry - Ingredients"],
)


@router.post(
    "",
    response_model=IngredientResponse,
    status_code=status.HTTP_201_CREATED,
)
async def createIngredient(
    request: IngredientCreateRequest,
    currentUser: CurrentUser,
    service: IngredientServiceDep,
):
    return await service.createIngredient(
        userId=currentUser.id,
        request=request,
    )


@router.get(
    "",
    response_model=list[IngredientResponse],
    status_code=status.HTTP_200_OK,
)
async def getAllIngredients(
    currentUser: CurrentUser,
    service: IngredientServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return await service.getAllIngredients(
        userId=currentUser.id,
        offset=offset,
        limit=limit,
    )


@router.get(
    "/{ingredientId}",
    response_model=IngredientResponse,
    status_code=status.HTTP_200_OK,
)
async def getIngredientById(
    ingredientId: int,
    currentUser: CurrentUser,
    service: IngredientServiceDep,
):
    return await service.getIngredientById(
        ingredientId=ingredientId,
        userId=currentUser.id,
    )


@router.patch(
    "/{ingredientId}",
    response_model=IngredientResponse,
    status_code=status.HTTP_200_OK,
)
async def updateIngredient(
    ingredientId: int,
    request: IngredientUpdateRequest,
    currentUser: CurrentUser,
    service: IngredientServiceDep,
):
    return await service.updateIngredient(
        ingredientId=ingredientId,
        userId=currentUser.id,
        request=request,
    )


@router.delete(
    "/{ingredientId}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def deleteIngredient(
    ingredientId: int,
    currentUser: CurrentUser,
    service: IngredientServiceDep,
):
    await service.deleteIngredient(
        ingredientId=ingredientId,
        userId=currentUser.id,
    )

    return None
