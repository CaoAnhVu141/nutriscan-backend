import json
import logging
from typing import Annotated

from fastapi import Depends
from openai import AsyncOpenAI, OpenAIError

from app.common.config import settings
from app.common.exception.base import BadRequestError
from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe
from app.modules.recipe.dto.RecipeAdjustment import RecipeAdjustmentRequest, RecipeAdjustmentResponse
from app.modules.recipe.enums.RecipeError import RecipeError
from app.modules.recipe.service.RecipeService import RecipeServiceDep
from app.modules.user.entity.User import User

logger = logging.getLogger(__name__)


class RecipeAdjustmentService:
    def __init__(self, recipeService: RecipeServiceDep) -> None:
        self.recipeService = recipeService

    async def preview(self, recipeId: int, user: User, request: RecipeAdjustmentRequest) -> RecipeAdjustmentResponse:
        recipe = await self.recipeService.getRecipeById(recipeId, user.id)
        if not settings.OPENAI_API_KEY:
            raise BadRequestError(RecipeError.LLM_UNAVAILABLE)

        original = {
            "title": recipe.title,
            "description": recipe.description,
            "cuisine": recipe.cuisine,
            "difficulty": recipe.difficulty,
            "servings": request.servings,
            "ingredients": [{"name": item.name, "quantity": str(item.quantity) if item.quantity is not None else None,
                             "unit": item.unit, "note": item.note} for item in recipe.ingredients],
            "steps": [{"stepNumber": item.stepNumber, "instruction": item.instruction,
                       "durationMinutes": item.durationMinutes, "ingredientUses": item.ingredientUses,
                       "completionCue": item.completionCue} for item in recipe.steps],
        }
        system = (
            "Bạn là trợ lý điều chỉnh công thức NutriScan. Trả đúng JSON một công thức, không markdown. "
            "Giữ nguyên món và các nguyên liệu đang có nếu có thể; chỉ thay đổi bước, thời gian, dụng cụ "
            "và định lượng khi cần để đáp ứng tình huống. Không dùng nguyên liệu người dùng dị ứng hoặc "
            "tự bịa nguyên liệu đang có. Với 'nấu cho trẻ em', giảm cay và muối, loại bỏ rượu và nêu rõ "
            "cảnh báo an toàn nếu cần. Mỗi bước phải có durationMinutes, completionCue và ingredientUses. "
            "Trả theo đúng schema GeneratedRecipe."
        )
        context = {"recipe": original, "situation": request.situation.strip(), "userProfile": {
            "dietStyle": user.profile.dietStyle.value if user.profile and user.profile.dietStyle else None,
            "spiceLevel": user.profile.spiceLevel.value if user.profile and user.profile.spiceLevel else None,
            "allergies": [item.ingredientName for item in user.restrictions if item.restrictionType.value == "allergic"],
        }}
        try:
            completion = await AsyncOpenAI(api_key=settings.OPENAI_API_KEY, timeout=settings.OPENAI_TIMEOUT_SECONDS).chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": json.dumps(context, ensure_ascii=False)}],
                response_format={"type": "json_object"},
            )
            raw = json.loads(completion.choices[0].message.content or "{}")
            if "recipe" in raw and isinstance(raw["recipe"], dict):
                raw = raw["recipe"]
            generated = GeneratedRecipe.model_validate(raw)
            return RecipeAdjustmentResponse(**generated.model_dump(), adjustment=request.situation.strip())
        except OpenAIError as error:
            logger.warning("Recipe adjustment unavailable: %s", type(error).__name__)
            raise BadRequestError(RecipeError.LLM_UNAVAILABLE) from error
        except (ValueError, TypeError, KeyError) as error:
            logger.warning("Recipe adjustment returned invalid JSON")
            raise BadRequestError(RecipeError.LLM_BAD_RESPONSE) from error


RecipeAdjustmentServiceDep = Annotated[RecipeAdjustmentService, Depends(RecipeAdjustmentService)]
