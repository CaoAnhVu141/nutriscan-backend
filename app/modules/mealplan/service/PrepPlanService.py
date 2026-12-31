import json
import logging
from typing import Annotated

from fastapi import Depends
from openai import AsyncOpenAI, OpenAIError
from pydantic import ValidationError

from app.common.config import settings
from app.common.exception.base import BadRequestError, NotFoundError
from app.modules.mealplan.dto.PrepPlanSchemas import PrepPlanResponse
from app.modules.mealplan.repository.MealPlanRepository import MealPlanRepositoryDep
from app.modules.recipe.repository.RecipeRepository import RecipeRepositoryDep

logger = logging.getLogger(__name__)

class PrepPlanService:
    def __init__(self, repository: MealPlanRepositoryDep, recipes: RecipeRepositoryDep) -> None:
        self.repository = repository
        self.recipes = recipes

    async def create(self, planId: int, userId: int) -> PrepPlanResponse:
        plan = await self.repository.get(planId, userId)
        if plan is None:
            raise NotFoundError("Không tìm thấy thực đơn")
        recipeIds = list(dict.fromkeys(slot.get("recipeId") for slot in plan.slots if slot.get("recipeId")))
        recipes = []
        for recipeId in recipeIds:
            recipe = await self.recipes.findByIdAndUserId(recipeId, userId)
            if recipe:
                recipes.append({"title": recipe.title, "ingredients": [item.name for item in recipe.ingredients], "steps": [
                    {"instruction": step.instruction, "durationMinutes": step.durationMinutes} for step in recipe.steps]})
        if not recipes:
            raise BadRequestError("Thực đơn chưa có công thức để lập kế hoạch sơ chế")
        if not settings.OPENAI_API_KEY:
            raise BadRequestError("Không kết nối được dịch vụ lập kế hoạch sơ chế")
        prompt = ("Bạn là điều phối viên bếp. Lập checklist sơ chế cho nhiều món, gộp nguyên liệu trùng, "
            "ưu tiên rửa rồi cắt, ướp sớm để có thời gian chờ, nấu món lâu trước và đánh dấu việc có thể làm song song. "
            "Trả JSON đúng schema {tasks:[{id,phase, title,instruction,minutes,mealTitles,parallelizable,timerMinutes}], "
            "totalMinutes, note}. phase chỉ wash|cut|marinate|cook|finish. Không tự thêm món hay nguyên liệu ngoài dữ liệu.")
        try:
            completion = await AsyncOpenAI(api_key=settings.OPENAI_API_KEY, timeout=settings.OPENAI_TIMEOUT_SECONDS).chat.completions.create(
                model=settings.OPENAI_MODEL, response_format={"type": "json_object"}, messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": json.dumps({"recipes": recipes}, ensure_ascii=False)},
                ],
            )
            return PrepPlanResponse.model_validate(json.loads(completion.choices[0].message.content or "{}"))
        except OpenAIError as error:
            logger.warning("Prep plan unavailable: %s", type(error).__name__)
            raise BadRequestError("Không kết nối được dịch vụ lập kế hoạch sơ chế") from error
        except (ValueError, ValidationError, TypeError) as error:
            logger.warning("Prep plan returned invalid JSON")
            raise BadRequestError("Dịch vụ lập kế hoạch sơ chế trả dữ liệu không hợp lệ") from error

PrepPlanServiceDep = Annotated[PrepPlanService, Depends(PrepPlanService)]
