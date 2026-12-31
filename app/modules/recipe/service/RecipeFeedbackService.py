from typing import Annotated

from fastapi import Depends

from app.common.exception.base import NotFoundError
from app.modules.recipe.dto.RecipeFeedback import FeedbackMemory, RecipeFeedbackRequest
from app.modules.recipe.entity.RecipeFeedback import RecipeFeedback
from app.modules.recipe.enums.RecipeError import RecipeError
from app.modules.recipe.repository.RecipeFeedbackRepository import RecipeFeedbackRepositoryDep
from app.modules.recipe.repository.RecipeRepository import RecipeRepositoryDep


class RecipeFeedbackService:
    def __init__(self, recipeRepository: RecipeRepositoryDep, feedbackRepository: RecipeFeedbackRepositoryDep) -> None:
        self.recipeRepository = recipeRepository
        self.feedbackRepository = feedbackRepository

    async def get(self, recipeId: int, userId: int) -> RecipeFeedback | None:
        recipe = await self.recipeRepository.findByIdAndUserId(recipeId, userId)
        if recipe is None:
            raise NotFoundError(RecipeError.RECIPE_NOT_FOUND)
        return await self.feedbackRepository.findByRecipeAndUser(recipeId, userId)

    async def upsert(self, recipeId: int, userId: int, request: RecipeFeedbackRequest) -> RecipeFeedback:
        feedback = await self.get(recipeId, userId)
        if feedback is None:
            feedback = RecipeFeedback(userId=userId, recipeId=recipeId)
        feedback.rating = request.rating
        feedback.reason = request.reason
        feedback.note = request.note
        return await self.feedbackRepository.save(feedback)

    async def generationMemory(self, userId: int) -> list[FeedbackMemory]:
        feedbacks = await self.feedbackRepository.findRecentByUser(userId)
        return [FeedbackMemory(
            rating=item.rating,
            reason=item.reason,
            title=item.recipe.title,
            cuisine=item.recipe.cuisine,
            difficulty=item.recipe.difficulty,
            minutes=(item.recipe.prepMinutes or 0) + (item.recipe.cookMinutes or 0) or None,
            ingredients=[ingredient.name for ingredient in item.recipe.ingredients][:12],
            note=item.note,
        ) for item in feedbacks]


RecipeFeedbackServiceDep = Annotated[RecipeFeedbackService, Depends(RecipeFeedbackService)]
