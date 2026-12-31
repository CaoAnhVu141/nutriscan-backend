import base64
import logging

from openai import AsyncOpenAI, OpenAIError

from app.common.config import settings

logger = logging.getLogger(__name__)

class RecipeImageService:
    async def generate(self, title: str, description: str | None) -> str | None:
        if not settings.OPENAI_API_KEY:
            return None
        prompt = (
            f"Ảnh món ăn hoàn thành: {title}. {description or ''} "
            "Ảnh chụp món ăn thật trong bát hoặc đĩa, ánh sáng tự nhiên, góc 45 độ, "
            "trình bày hấp dẫn, không chữ, không logo, không người, không nguyên liệu sống riêng lẻ."
        )
        try:
            result = await AsyncOpenAI(api_key=settings.OPENAI_API_KEY, timeout=settings.OPENAI_TIMEOUT_SECONDS).images.generate(
                model=settings.OPENAI_IMAGE_MODEL, prompt=prompt, size="1024x1024"
            )
            image = result.data[0]
            if getattr(image, "url", None):
                return image.url
            encoded = getattr(image, "b64_json", None)
            return f"data:image/png;base64,{encoded}" if encoded else None
        except (OpenAIError, IndexError, AttributeError, TypeError) as error:
            logger.warning("Không tạo được ảnh cho công thức %s: %s", title, type(error).__name__)
            return None
