from typing import Annotated

from fastapi import APIRouter, File, Query, UploadFile, status

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dependency.CurrentUser import CurrentUser
from app.modules.recipe.dto.RecipeCatalog import RECIPE_CATALOG
from app.modules.recipe.dto.RecipeCatalogResponse import RecipeCatalogItem
from app.modules.recipe.dto.RecipeGenerateRequest import RecipeGenerateRequest
from app.modules.recipe.dto.RecipeCook import RecipeCookRequest, RecipeCookPreviewResponse, RecipeCookResponse
from app.modules.recipe.dto.RecipeCookingQuestion import RecipeCookingAnswer, RecipeCookingQuestion
from app.modules.recipe.dto.RecipeFeedback import RecipeFeedbackRequest, RecipeFeedbackResponse, MyRecipeFeedbackResponse
from app.modules.recipe.dto.RecipeAdjustment import RecipeAdjustmentRequest, RecipeAdjustmentResponse
from app.modules.recipe.dto.RecipeResponse import (
    RecipeResponse,
    RecipeSuggestionResponse,
)
from app.modules.recipe.enums.RecipeSuccess import RecipeSuccess
from app.modules.recipe.service.RecipeService import RecipeServiceDep
from app.modules.recipe.service.RecipeCookingAssistant import RecipeCookingAssistantDep
from app.modules.recipe.service.RecipeFeedbackService import RecipeFeedbackServiceDep
from app.modules.recipe.service.RecipeAdjustmentService import RecipeAdjustmentServiceDep
from app.modules.recipe.service.RecipeStepPhotoCheckService import RecipeStepPhotoCheckServiceDep
from app.modules.recipe.dto.RecipeStepPhotoCheck import RecipeStepPhotoCheckResponse
from app.modules.recipe.dto.RecipeShoppingList import RecipeShoppingListRequest, RecipeShoppingListResponse
from app.modules.recipe.service.RecipeShoppingListService import RecipeShoppingListServiceDep
from app.modules.recipe.dto.RecipeComparison import RecipeComparisonRequest, RecipeComparisonResponse
from app.modules.recipe.service.RecipeComparisonService import RecipeComparisonServiceDep
from app.modules.nutrition.service.MealLogService import MealLogServiceDep
from app.modules.recipe.dto.FoodChat import FoodChatRequest, FoodChatResponse
from app.modules.recipe.service.FoodChatService import FoodChatServiceDep
from app.modules.recipe.service.CatalogImageService import (
    applyCatalogImages,
    ensureCatalogImagesWarmup,
)

router = APIRouter(prefix="/recipes", tags=["Recipes"])

@router.post("/food-chat", response_model=ApiResponse[FoodChatResponse])
async def foodChat(request: FoodChatRequest, currentUser: CurrentUser, service: FoodChatServiceDep):
    return ApiResponse.ok(await service.answer(request))

@router.post("/compare", response_model=ApiResponse[RecipeComparisonResponse])
async def compareRecipes(request: RecipeComparisonRequest, currentUser: CurrentUser, service: RecipeComparisonServiceDep):
    return ApiResponse.ok(await service.compare(currentUser.id, request))

@router.post("/shopping-list", response_model=ApiResponse[RecipeShoppingListResponse])
async def buildRecipeShoppingList(request: RecipeShoppingListRequest, currentUser: CurrentUser, service: RecipeShoppingListServiceDep):
    return ApiResponse.ok(await service.build(currentUser.id, request))


@router.get(
    "/catalog",
    response_model=ApiResponse[list[RecipeCatalogItem]],
    summary="Danh mục món tham khảo",
)
async def getRecipeCatalog():
    ensureCatalogImagesWarmup(RECIPE_CATALOG)
    return ApiResponse.ok(applyCatalogImages(RECIPE_CATALOG))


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
    feedbackService: RecipeFeedbackServiceDep,
    nutritionService: MealLogServiceDep,
):
    memory = await feedbackService.generationMemory(currentUser.id)
    daily = await nutritionService.getDailyNutrition(currentUser)
    targetCalories = daily.goalCalories
    nutritionContext = {
        "consumedCalories": str(daily.consumedCalories),
        "remainingCalories": str(daily.remainingCalories) if daily.remainingCalories is not None else None,
        "goalCalories": targetCalories,
        "proteinConsumedG": str(daily.proteinG),
        "carbsConsumedG": str(daily.carbsG),
        "fatConsumedG": str(daily.fatG),
    }
    suggestions = await service.generateRecipes(user=currentUser, request=request, feedbackHistory=memory, nutritionContext=nutritionContext)

    responses = []
    for recipe, result, nutrition in suggestions:
        currentRecipe = service.applyAvailability(
            RecipeResponse.model_validate(recipe), result.ingredientAvailability
        )
        explanationParts = []
        if result.availableIngredients:
            explanationParts.append("Có sẵn: " + ", ".join(result.availableIngredients[:8]))
        if result.expiringIngredientsUsed:
            explanationParts.append("Nên dùng sớm: " + ", ".join(result.expiringIngredientsUsed[:5]))
        if result.missingIngredients:
            explanationParts.append("Còn thiếu: " + ", ".join(result.missingIngredients[:5]))
        if result.unknownIngredients:
            explanationParts.append("Chưa rõ lượng: " + ", ".join(result.unknownIngredients[:5]))
        responses.append(
            RecipeSuggestionResponse(
                recipe=currentRecipe,
                matchScore=result.matchScore,
                missingIngredients=result.missingIngredients,
                unknownIngredients=result.unknownIngredients,
                expiringIngredientsUsed=result.expiringIngredientsUsed,
                ingredientAvailability=result.ingredientAvailability,
                canCook=currentRecipe.canCook,
                dislikedUsed=result.dislikedUsed,
                nutritionCoverage=nutrition.coveragePercent,
                availableIngredients=result.availableIngredients,
                explanation=" · ".join(explanationParts) or "Được chọn theo nguyên liệu và hồ sơ của bạn.",
                nutritionContext=nutritionContext,
            )
        )
    return ApiResponse.ok(responses, RecipeSuccess.RECIPES_GENERATED)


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
    recipes = await service.getAllRecipeResponses(
        userId=currentUser.id, offset=offset, limit=limit, favoriteOnly=favoriteOnly
    )
    return ApiResponse.ok(recipes)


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
    recipe = await service.getRecipeResponseById(recipeId=recipeId, userId=currentUser.id)
    return ApiResponse.ok(recipe)


@router.get(
    "/{recipeId}/feedback",
    response_model=ApiResponse[MyRecipeFeedbackResponse],
    summary="Phản hồi của tôi về công thức",
)
async def getRecipeFeedback(recipeId: int, currentUser: CurrentUser, service: RecipeFeedbackServiceDep):
    feedback = await service.get(recipeId, currentUser.id)
    return ApiResponse.ok(MyRecipeFeedbackResponse(
        feedback=RecipeFeedbackResponse.model_validate(feedback) if feedback else None
    ))


@router.put(
    "/{recipeId}/feedback",
    response_model=ApiResponse[RecipeFeedbackResponse],
    summary="Lưu hoặc sửa phản hồi công thức",
)
async def saveRecipeFeedback(
    recipeId: int,
    request: RecipeFeedbackRequest,
    currentUser: CurrentUser,
    service: RecipeFeedbackServiceDep,
):
    feedback = await service.upsert(recipeId, currentUser.id, request)
    return ApiResponse.ok(RecipeFeedbackResponse.model_validate(feedback))


@router.get(
    "/{recipeId}/servings-preview",
    response_model=ApiResponse[RecipeResponse],
    summary="Xem lượng nguyên liệu theo số khẩu phần, không sửa công thức gốc",
)
async def previewRecipeServings(
    recipeId: int,
    currentUser: CurrentUser,
    service: RecipeServiceDep,
    servings: Annotated[int, Query(ge=1, le=20)],
):
    recipe = await service.previewRecipeServings(recipeId, currentUser.id, servings)
    return ApiResponse.ok(recipe)


@router.post(
    "/{recipeId}/ask",
    response_model=ApiResponse[RecipeCookingAnswer],
    summary="Hỏi AI về bước đang nấu",
)
async def askCookingAssistant(
    recipeId: int,
    request: RecipeCookingQuestion,
    currentUser: CurrentUser,
    assistant: RecipeCookingAssistantDep,
):
    return ApiResponse.ok(await assistant.answer(recipeId, currentUser, request))

@router.post("/{recipeId}/step-photo-check", response_model=ApiResponse[RecipeStepPhotoCheckResponse], summary="Kiểm tra ảnh món ở bước đang nấu")
async def checkStepPhoto(recipeId: int, stepNumber: int, servings: int, currentUser: CurrentUser, service: RecipeStepPhotoCheckServiceDep, image: UploadFile = File(...)):
    return ApiResponse.ok(await service.check(recipeId, currentUser, stepNumber, servings, image))


@router.post(
    "/{recipeId}/adjust-preview",
    response_model=ApiResponse[RecipeAdjustmentResponse],
    summary="Tạo bản xem trước công thức theo tình huống",
)
async def adjustRecipePreview(
    recipeId: int,
    request: RecipeAdjustmentRequest,
    currentUser: CurrentUser,
    service: RecipeAdjustmentServiceDep,
):
    return ApiResponse.ok(await service.preview(recipeId, currentUser, request))


@router.post(
    "/{recipeId}/cook/preview",
    response_model=ApiResponse[RecipeCookPreviewResponse],
    summary="Xem trước số lượng và lô nguyên liệu sẽ trừ",
)
async def previewCookRecipe(
    recipeId: int,
    request: RecipeCookRequest,
    currentUser: CurrentUser,
    service: RecipeServiceDep,
):
    return ApiResponse.ok(await service.previewCookRecipe(recipeId, currentUser.id, request))


@router.post(
    "/{recipeId}/cook",
    response_model=ApiResponse[RecipeCookResponse],
    summary="Xác nhận đã nấu và trừ nguyên liệu trong tủ",
)
async def cookRecipe(
    recipeId: int,
    request: RecipeCookRequest,
    currentUser: CurrentUser,
    service: RecipeServiceDep,
):
    result = await service.cookRecipe(recipeId, currentUser.id, request)
    return ApiResponse.ok(result, RecipeSuccess.RECIPE_COOKED)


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
    pantryStock = await service.getPantryStock(currentUser.id)
    return ApiResponse.ok(
        service.toCurrentRecipeResponse(recipe, pantryStock),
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
