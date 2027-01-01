from datetime import date
from decimal import Decimal, ROUND_HALF_UP, ROUND_UP
from typing import Annotated

from fastapi import Depends

from app.common.exception.base import BadRequestError, ConflictError, NotFoundError
from app.modules.nutrition.dto.NutritionFacts import RecipeNutrition
from app.modules.nutrition.service.NutritionService import NutritionServiceDep
from app.modules.pantry.repository.IngredientRepository import IngredientRepositoryDep
from app.modules.pantry.repository.KitchenToolRepository import KitchenToolRepositoryDep
from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipeIngredient
from app.modules.recipe.dto.IngredientAvailability import IngredientAvailability, PantryStockItem
from app.modules.recipe.dto.RecipeGenerateRequest import RecipeGenerateRequest
from app.modules.recipe.dto.RecipeCook import RecipeCookRequest, RecipeCookPreviewResponse, RecipeCookResponse
from app.modules.recipe.dto.RecipeMatchResult import RecipeMatchResult
from app.modules.recipe.dto.RecipeFeedback import FeedbackMemory
from app.modules.recipe.dto.RecipeResponse import RecipeResponse
from app.modules.recipe.entity.Recipe import Recipe
from app.modules.recipe.entity.RecipeIngredient import RecipeIngredient
from app.modules.recipe.entity.RecipeStep import RecipeStep
from app.modules.recipe.enums.RecipeError import RecipeError
from app.modules.recipe.enums.RecipeSource import RecipeSource
from app.modules.recipe.integration.RecipeClientProvider import RecipeClientDep
from app.modules.recipe.integration.RecipeGenerationInput import (
    RecipeGenerationInput,
)
from app.modules.recipe.repository.RecipeRepository import RecipeRepositoryDep
from app.modules.recipe.service.RuleEngine import RuleEngine, check_ingredient_quantity, normalize_stock_name
from app.modules.recipe.service.RecipeConsumptionPlanner import plan_recipe_consumption
from app.modules.recipe.service.RecipeStepGuidance import validated_step_uses
from app.modules.recipe.service.RecipeImageService import RecipeImageService
from app.modules.user.entity.User import User
from app.modules.user.enums.RestrictionType import RestrictionType

PANTRY_FETCH_LIMIT = 200

class RecipeService:

    def __init__(
        self,
        recipeRepository: RecipeRepositoryDep,
        ingredientRepository: IngredientRepositoryDep,
        kitchenToolRepository: KitchenToolRepositoryDep,
        recipeClient: RecipeClientDep,
        nutritionService: NutritionServiceDep,
    ) -> None:
        self.recipeRepository = recipeRepository
        self.ingredientRepository = ingredientRepository
        self.kitchenToolRepository = kitchenToolRepository
        self.recipeClient = recipeClient
        self.nutritionService = nutritionService

    async def getPantryStock(self, userId: int) -> list[PantryStockItem]:
        ingredients = []
        offset = 0
        while True:
            page = await self.ingredientRepository.findAllByUserId(
                userId=userId, offset=offset, limit=PANTRY_FETCH_LIMIT
            )
            ingredients.extend(page)
            if len(page) < PANTRY_FETCH_LIMIT:
                break
            offset += PANTRY_FETCH_LIMIT

        today = date.today()
        return [
            PantryStockItem(
                id=getattr(item, "id", None),
                name=item.name,
                quantity=item.quantity,
                unit=item.unit,
                expiryDate=item.expiryDate,
            )
            for item in ingredients
            if item.expiryDate >= today and item.quantity > 0
        ]

    async def buildGenerationInput(
        self,
        user: User,
        request: RecipeGenerateRequest,
        feedbackHistory: list[FeedbackMemory] | None = None,
        nutritionContext: dict[str, str | int | None] | None = None,
    ) -> RecipeGenerationInput:

        allPantryStock = await self.getPantryStock(user.id)
        selectedIds = request.selectedIngredientIds
        if selectedIds is not None:
            if not selectedIds:
                raise BadRequestError(RecipeError.EMPTY_SELECTION)
            validIds = {item.id for item in allPantryStock}
            if any(itemId not in validIds for itemId in selectedIds):
                raise BadRequestError(RecipeError.INVALID_INGREDIENT_SELECTION)
            chosen = set(selectedIds)
            pantryStock = [item for item in allPantryStock if item.id in chosen]
        else:
            pantryStock = allPantryStock
        selectedNames = {normalize_stock_name(item.name) for item in pantryStock}
        excludedIngredients = sorted({
            item.name for item in allPantryStock
            if normalize_stock_name(item.name) not in selectedNames
        }, key=str.casefold)
        tools = await self.kitchenToolRepository.findAllByUserId(
            userId=user.id, offset=0, limit=PANTRY_FETCH_LIMIT
        )

        availableIngredients = [item.name for item in pantryStock]
        availableIngredients.extend(
            name.strip() for name in request.extraIngredients if name.strip()
        )

        if not availableIngredients and not request.naturalLanguageRequest:
            raise BadRequestError(RecipeError.EMPTY_PANTRY)

        profile = user.profile

        return RecipeGenerationInput(
            availableIngredients=availableIngredients,
            excludedIngredients=excludedIngredients,
            pantryStock=pantryStock,
            availableTools=[tool.name for tool in tools],
            allergicIngredients=[
                item.ingredientName
                for item in user.restrictions
                if item.restrictionType == RestrictionType.ALLERGIC
            ],
            dislikedIngredients=[
                item.ingredientName
                for item in user.restrictions
                if item.restrictionType == RestrictionType.DISLIKED
            ],
            favoriteCuisines=[item.cuisineName for item in user.favoriteCuisines],
            feedbackHistory=feedbackHistory or [],
            spiceLevel=profile.spiceLevel if profile else None,
            dietStyle=profile.dietStyle if profile else None,
            budgetPerMeal=profile.budgetPerMeal if profile else None,
            servings=request.servings,
            recipeCount=request.recipeCount,
            naturalLanguageRequest=request.naturalLanguageRequest,
            nutritionContext=nutritionContext,
        )

    @staticmethod
    def applyAvailability(
        response: RecipeResponse,
        availability: list[IngredientAvailability],
    ) -> RecipeResponse:
        response.ingredientAvailability = availability
        response.canCook = bool(availability) and all(
            item.status == "enough" for item in availability
        )
        for ingredient, item in zip(response.ingredients, availability):
            ingredient.isAvailable = item.status == "enough"
        return response

    @classmethod
    def withCurrentAvailability(
        cls,
        response: RecipeResponse,
        pantryStock: list[PantryStockItem],
    ) -> RecipeResponse:
        availability = [
            check_ingredient_quantity(
                GeneratedRecipeIngredient(
                    name=item.name,
                    quantity=item.quantity,
                    unit=item.unit,
                ),
                pantryStock,
            )
            for item in response.ingredients
        ]
        return cls.applyAvailability(response, availability)

    @classmethod
    def toCurrentRecipeResponse(
        cls,
        recipe: Recipe,
        pantryStock: list[PantryStockItem],
    ) -> RecipeResponse:
        return cls.withCurrentAvailability(RecipeResponse.model_validate(recipe), pantryStock)

    @classmethod
    def toScaledRecipeResponse(
        cls,
        recipe: Recipe,
        pantryStock: list[PantryStockItem],
        servings: int,
    ) -> RecipeResponse:
        if not 1 <= servings <= 20:
            raise BadRequestError(RecipeError.INVALID_SERVINGS)
        response = RecipeResponse.model_validate(recipe)
        ratio = Decimal(servings) / Decimal(recipe.servings)
        response.servings = servings
        for ingredient in response.ingredients:
            if ingredient.quantity is not None:
                ingredient.quantity = (ingredient.quantity * ratio).quantize(
                    Decimal("0.001"), rounding=ROUND_UP
                )
        for step in response.steps:
            for item in step.ingredientUses:
                item.quantity = (item.quantity * ratio).quantize(
                    Decimal("0.001"), rounding=ROUND_UP
                )
        if response.estimatedCost is not None:
            response.estimatedCost = (response.estimatedCost * ratio).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
        return cls.withCurrentAvailability(response, pantryStock)

    @staticmethod
    def toEntity(result: RecipeMatchResult, userId: int) -> Recipe:

        generated = result.recipe
        availableSet = set(result.availableIngredients)
        step_uses = validated_step_uses(generated)

        recipe = Recipe(
            userId=userId,
            title=generated.title,
            description=generated.description,
            imageUrl=None,
            cuisine=generated.cuisine,
            difficulty=generated.difficulty.value,
            servings=generated.servings,
            prepMinutes=generated.prepMinutes,
            cookMinutes=generated.cookMinutes,
            estimatedCost=generated.estimatedCost,
            source=RecipeSource.AI_GENERATED.value,
            isFavorite=False,
        )

        recipe.ingredients = [
            RecipeIngredient(
                name=item.name,
                quantity=item.quantity,
                unit=item.unit,
                note=item.note,
                isAvailable=item.name in availableSet,
            )
            for item in generated.ingredients
        ]

        recipe.steps = [
            RecipeStep(
                stepNumber=step.stepNumber,
                instruction=step.instruction,
                durationMinutes=step.durationMinutes,
                ingredientUses=step_uses[index],
                completionCue=step.completionCue,
            )
            for index, step in enumerate(generated.steps)
        ]

        return recipe

    async def generateRecipes(
        self,
        user: User,
        request: RecipeGenerateRequest,
        feedbackHistory: list[FeedbackMemory] | None = None,
        nutritionContext: dict[str, str | int | None] | None = None,
    ) -> list[tuple[Recipe, RecipeMatchResult, RecipeNutrition]]:

        generationInput = await self.buildGenerationInput(user, request, feedbackHistory, nutritionContext)

        generated = await self.recipeClient.generateRecipes(generationInput)

        accepted = RuleEngine.filterRecipes(generated, generationInput)

        if not accepted:
            raise BadRequestError(RecipeError.NO_RECIPE_MATCHED)

        entities = [self.toEntity(result, user.id) for result in accepted]

        nutritions = [
            self.nutritionService.applyToRecipe(entity) for entity in entities
        ]

        await self.recipeRepository.saveAll(entities)

        # Ảnh là phần bổ trợ; lỗi tạo ảnh không được làm hỏng việc tạo công thức.
        imageService = RecipeImageService()
        for entity in entities:
            entity.imageUrl = await imageService.generate(
                entity.title,
                entity.description,
                [ingredient.name for ingredient in entity.ingredients],
            )
        await self.recipeRepository.updateAll(entities)

        return list(zip(entities, accepted, nutritions))

    async def getAllRecipes(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
        favoriteOnly: bool = False,
    ) -> list[Recipe]:
        return await self.recipeRepository.findAllByUserId(
            userId=userId, offset=offset, limit=limit, favoriteOnly=favoriteOnly
        )

    async def getAllRecipeResponses(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
        favoriteOnly: bool = False,
    ) -> list[RecipeResponse]:
        recipes = await self.getAllRecipes(userId, offset, limit, favoriteOnly)
        pantryStock = await self.getPantryStock(userId)
        return [self.toCurrentRecipeResponse(recipe, pantryStock) for recipe in recipes]

    async def getRecipeById(self, recipeId: int, userId: int) -> Recipe:
        recipe = await self.recipeRepository.findByIdAndUserId(
            recipeId=recipeId, userId=userId
        )
        if recipe is None:
            raise NotFoundError(RecipeError.RECIPE_NOT_FOUND)
        return recipe

    async def getRecipeResponseById(self, recipeId: int, userId: int) -> RecipeResponse:
        recipe = await self.getRecipeById(recipeId, userId)
        pantryStock = await self.getPantryStock(userId)
        return self.toCurrentRecipeResponse(recipe, pantryStock)

    async def previewRecipeServings(
        self, recipeId: int, userId: int, servings: int
    ) -> RecipeResponse:
        recipe = await self.getRecipeById(recipeId, userId)
        pantryStock = await self.getPantryStock(userId)
        return self.toScaledRecipeResponse(recipe, pantryStock, servings)

    async def previewCookRecipe(
        self, recipeId: int, userId: int, request: RecipeCookRequest
    ) -> RecipeCookPreviewResponse:
        recipe = await self.getRecipeById(recipeId, userId)
        stock = await self.ingredientRepository.findConsumableByUserId(userId)
        return plan_recipe_consumption(recipe, request, stock)

    async def cookRecipe(
        self, recipeId: int, userId: int, request: RecipeCookRequest
    ) -> RecipeCookResponse:
        recipe = await self.getRecipeById(recipeId, userId)
        stock = await self.ingredientRepository.findConsumableByUserId(
            userId, forUpdate=True
        )
        plan = plan_recipe_consumption(recipe, request, stock)
        if not plan.canCook:
            raise ConflictError(RecipeError.INSUFFICIENT_PANTRY_STOCK)

        byId = {item.id: item for item in stock}
        deductions = [deduction for item in plan.items for deduction in item.deductions]
        for deduction in deductions:
            batch = byId[deduction.pantryIngredientId]
            remainingQuantity = batch.quantity - deduction.quantity
            if remainingQuantity == 0:
                await self.ingredientRepository.delete(batch)
            else:
                batch.quantity = remainingQuantity
                await self.ingredientRepository.update(batch)

        pantryStock = await self.getPantryStock(userId)
        return RecipeCookResponse(
            recipe=self.toCurrentRecipeResponse(recipe, pantryStock),
            deductions=deductions,
        )

    async def toggleFavorite(self, recipeId: int, userId: int) -> Recipe:
        recipe = await self.getRecipeById(recipeId=recipeId, userId=userId)
        recipe.isFavorite = not recipe.isFavorite
        return await self.recipeRepository.update(recipe)

    async def deleteRecipe(self, recipeId: int, userId: int) -> None:
        recipe = await self.getRecipeById(recipeId=recipeId, userId=userId)
        await self.recipeRepository.delete(recipe)


RecipeServiceDep = Annotated[RecipeService, Depends(RecipeService)]
