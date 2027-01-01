import asyncio
import logging

import cloudinary
import cloudinary.uploader
from openai import AsyncOpenAI, OpenAIError

from app.common.config import settings

logger = logging.getLogger(__name__)

class RecipeImageService:
    async def generate(
        self,
        title: str,
        description: str | None,
        ingredients: list[str] | None = None,
    ) -> str | None:
        if not settings.OPENAI_API_KEY:
            return None
        if not all((settings.CLOUDINARY_CLOUD_NAME, settings.CLOUDINARY_API_KEY, settings.CLOUDINARY_API_SECRET)):
            logger.warning("Cloudinary chưa được cấu hình; bỏ qua upload ảnh cho %s", title)
            return None
        ingredientList = ", ".join(item.strip() for item in (ingredients or []) if item.strip())
        prompt = (
            "Tạo ảnh chụp món ăn đã nấu xong, chính xác theo công thức sau. "
            f"Tên món bắt buộc phải thể hiện đúng: {title}. "
            f"Mô tả món: {description or 'không có'}. "
            f"Các nguyên liệu chính của món: {ingredientList or 'hãy bám sát tên và mô tả món'}. "
            "Tên món và danh sách nguyên liệu là căn cứ ưu tiên để quyết định món trong ảnh. "
            "Không thay món bằng salad, rau trộn hoặc một món phổ biến khác nếu tên món không nói như vậy. "
            "Chỉ chụp một phần ăn hoàn chỉnh trong bát hoặc đĩa; nguyên liệu chính phải nhìn thấy "
            "và phù hợp với tên món. Ảnh chân thực, ánh sáng tự nhiên, góc chụp 45 độ, "
            "trình bày hấp dẫn; không chữ, không logo, không người, không collage, "
            "không bày nguyên liệu sống riêng lẻ thay cho món đã nấu."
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
