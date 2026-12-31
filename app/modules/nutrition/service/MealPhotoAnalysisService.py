import base64
import json
import logging
from typing import Annotated

from fastapi import Depends, UploadFile
from openai import AsyncOpenAI, OpenAIError
from pydantic import ValidationError

from app.common.config import settings
from app.common.exception.base import BadRequestError
from app.modules.nutrition.dto.MealPhotoAnalysis import MealPhotoAnalysisResponse
from app.modules.nutrition.enums.NutritionError import NutritionError

logger = logging.getLogger(__name__)
MAX_MEAL_IMAGE_BYTES = 10 * 1024 * 1024

class MealPhotoAnalysisService:
    async def analyze(self, image: UploadFile) -> MealPhotoAnalysisResponse:
        contentType = image.content_type or ""
        if not contentType.startswith("image/"):
            raise BadRequestError(NutritionError.INVALID_MEAL_IMAGE)
        imageBytes = await image.read()
        if not imageBytes or len(imageBytes) > MAX_MEAL_IMAGE_BYTES:
            raise BadRequestError(NutritionError.INVALID_MEAL_IMAGE)
        if not settings.OPENAI_API_KEY:
            raise BadRequestError(NutritionError.VISION_UNAVAILABLE)
        prompt = ("Bạn là chuyên gia ước lượng dinh dưỡng từ ảnh món ăn. Trả đúng JSON, không markdown. "
            "Nhận diện món chính nhìn thấy, ước lượng khẩu phần và dinh dưỡng gần đúng cho TOÀN BỘ đĩa ăn. "
            "Không thêm món không nhìn thấy; nếu không chắc thì giảm confidence và ghi chú. "
            "Schema: {displayName:string, servings:number, caloriesKcal:number|null, proteinG:number|null, "
            "carbsG:number|null, fatG:number|null, confidence:0-100, note:string|null}.")
        encoded = base64.b64encode(imageBytes).decode("ascii")
        try:
            completion = await AsyncOpenAI(api_key=settings.OPENAI_API_KEY, timeout=settings.OPENAI_TIMEOUT_SECONDS).chat.completions.create(
                model=settings.OPENAI_MODEL, response_format={"type": "json_object"}, messages=[{"role": "user", "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:{contentType};base64,{encoded}", "detail": "high"}},
                ]}],
            )
            return MealPhotoAnalysisResponse.model_validate(json.loads(completion.choices[0].message.content or "{}"))
        except OpenAIError as error:
            logger.warning("Meal photo analysis unavailable: %s", type(error).__name__)
            raise BadRequestError(NutritionError.VISION_UNAVAILABLE) from error
        except (ValueError, ValidationError, TypeError) as error:
            logger.warning("Meal photo analysis returned invalid JSON")
            raise BadRequestError(NutritionError.VISION_UNAVAILABLE) from error

MealPhotoAnalysisServiceDep = Annotated[MealPhotoAnalysisService, Depends(MealPhotoAnalysisService)]
