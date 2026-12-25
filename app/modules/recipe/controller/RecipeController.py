from typing import Annotated

from fastapi import APIRouter, Query, status

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.recipe.dto.RecipeCatalog import RECIPE_CATALOG
from app.modules.recipe.dto.RecipeCatalogResponse import RecipeCatalogItem
from app.modules.recipe.dto.RecipeGenerateRequest import RecipeGenerateRequest
from app.modules.recipe.dto.RecipeResponse import (
    RecipeResponse,
    RecipeSuggestionResponse,
)
from app.modules.recipe.enums.RecipeSuccess import RecipeSuccess
from app.modules.recipe.service.RecipeService import RecipeServiceDep

router = APIRouter(prefix="/recipes", tags=["Recipes"])


@router.get(
    "/catalog",
    response_model=ApiResponse[list[RecipeCatalogItem]],
    summary="Danh mục món tham khảo",
)
async def getRecipeCatalog():
    return ApiResponse.ok(list(RECIPE_CATALOG))


@router.post(
    "/generate",
    response_model=ApiResponse[list[RecipeSuggestionResponse]],
    status_code=status.HTTP_201_CREATED,
    summary="Gợi ý món ăn từ tủ nguyên liệu",
)
async def generateRecipes(
    request: RecipeGenerateRequest,
    currentUser: CurrentUser,
    service: RecipeServiceDep,
):
    suggestions = await service.generateRecipes(user=currentUser, request=request)

    return ApiResponse.ok(
        [
            RecipeSuggestionResponse(
            recipe=RecipeResponse.model_validate(recipe),
            matchScore=result.matchScore,
            missingIngredients=result.missingIngredients,
            unknownIngredients=result.unknownIngredients,
            ingredientAvailability=result.ingredientAvailability,
            canCook=bool(result.ingredientAvailability) and all(
                item.status == "enough"
                for item in result.ingredientAvailability
            ),
            dislikedUsed=result.dislikedUsed,
            nutritionCoverage=nutrition.coveragePercent,
        )
            for recipe, result, nutrition in suggestions
        ],
        RecipeSuccess.RECIPES_GENERATED,
    )


@router.get(
    "",
    response_model=ApiResponse[list[RecipeResponse]],
    summary="Danh sách công thức đã lưu",
)
async def getAllRecipes(
    currentUser: CurrentUser,
    service: RecipeServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    favoriteOnly: Annotated[bool, Query()] = False,
):
    recipes = await service.getAllRecipes(
        userId=currentUser.id, offset=offset, limit=limit, favoriteOnly=favoriteOnly
    )
    return ApiResponse.ok(
        [RecipeResponse.model_validate(item) for item in recipes]
    )


@router.get(
    "/{recipeId}",
    response_model=ApiResponse[RecipeResponse],
    summary="Chi tiết công thức",
)
async def getRecipeById(
    recipeId: int,
    currentUser: CurrentUser,
    service: RecipeServiceDep,
):
    recipe = await service.getRecipeById(recipeId=recipeId, userId=currentUser.id)
    return ApiResponse.ok(RecipeResponse.model_validate(recipe))


@router.patch(
    "/{recipeId}/favorite",
    response_model=ApiResponse[RecipeResponse],
    summary="Bật/tắt yêu thích",
)
async def toggleFavorite(
    recipeId: int,
    currentUser: CurrentUser,
    service: RecipeServiceDep,
):
    recipe = await service.toggleFavorite(recipeId=recipeId, userId=currentUser.id)
    return ApiResponse.ok(
        RecipeResponse.model_validate(recipe),
        RecipeSuccess.RECIPE_FAVORITE_UPDATED,
    )


@router.delete(
    "/{recipeId}",
    response_model=ApiResponse[None],
    summary="Xoá công thức",
)
async def deleteRecipe(
    recipeId: int,
    currentUser: CurrentUser,
    service: RecipeServiceDep,
):
    await service.deleteRecipe(recipeId=recipeId, userId=currentUser.id)
    return ApiResponse.ok(None, RecipeSuccess.RECIPE_DELETED)
