import asyncio
import logging

import cloudinary
import cloudinary.uploader
from openai import AsyncOpenAI, OpenAIError

from app.common.config import settings

logger = logging.getLogger(__name__)

class RecipeImageService:
    async def generate(self, title: str, description: str | None) -> str | None:
        if not settings.OPENAI_API_KEY:
            return None
        if not all((settings.CLOUDINARY_CLOUD_NAME, settings.CLOUDINARY_API_KEY, settings.CLOUDINARY_API_SECRET)):
            logger.warning("Cloudinary chưa được cấu hình; bỏ qua upload ảnh cho %s", title)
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
                imageData = image.url
            else:
                encoded = getattr(image, "b64_json", None)
                if not encoded:
                    return None
                imageData = f"data:image/png;base64,{encoded}"
            cloudinary.config(
                cloud_name=settings.CLOUDINARY_CLOUD_NAME,
                api_key=settings.CLOUDINARY_API_KEY,
                api_secret=settings.CLOUDINARY_API_SECRET,
                secure=True,
            )
            uploaded = await asyncio.to_thread(
                cloudinary.uploader.upload,
                imageData,
                folder="nutriscan/recipes",
                resource_type="image",
                overwrite=False,
            )
            secureUrl = uploaded.get("secure_url")
            return secureUrl if isinstance(secureUrl, str) else None
        except Exception as error:
            logger.warning("Không tạo được ảnh cho công thức %s: %s", title, type(error).__name__)
            return None
