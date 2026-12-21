import base64
import json
import logging

from openai import AsyncOpenAI, OpenAIError
from pydantic import ValidationError

from app.common.config import settings
from app.common.exception.base import BadRequestError
from app.modules.pantry.dto.DetectedIngredient import DetectedIngredient
from app.modules.pantry.enums.IngredientCategory import IngredientCategory
from app.modules.pantry.enums.PantryError import PantryError

logger = logging.getLogger(__name__)

VISION_PROMPT = """\
Bạn nhìn ảnh và liệt kê các nguyên liệu nấu ăn thấy được. Mục tiêu là ghi
nhận những gì thật sự có trong ảnh, không tạo danh sách theo một công thức món ăn.

Quy tắc:
1. CHỈ trả về JSON hợp lệ, không giải thích, không bọc markdown.
2. Tên nguyên liệu viết bằng tiếng Việt, dùng tên phổ thông ở chợ Việt Nam
   (ví dụ "Cà chua", "Thịt heo", "Hành lá"), viết hoa chữ cái đầu.
3. Bỏ qua đồ vật không ăn được: hộp nhựa, dao, thớt, chai nước rửa chén.
4. confidence là số nguyên 0-100, thể hiện mức chắc chắn của bạn.
5. category phải là một trong: {categories}
6. Không thấy nguyên liệu nào thì trả về danh sách rỗng.
7. Chỉ nhận diện nguyên liệu nhìn thấy rõ trong ảnh. Không suy đoán nguyên liệu
   bị che khuất, gia vị không thấy được, hay món ăn từ bao bì/trang trí.
8. Nếu không chắc tên cụ thể, dùng tên nhóm phổ thông (ví dụ "Rau xanh")
   và hạ confidence. Gộp các vật cùng loại vào một mục, không lặp tên.
9. quantity và unit là số lượng ước tính TỪ HÌNH, chỉ điền khi đếm được
   vật riêng lẻ hoặc đọc rõ số lượng trên bao bì. Ví dụ: 3 quả cà chua
   => quantity 3, unit "quả"; 2 hộp sữa => quantity 2, unit "hộp".
10. Không đoán khối lượng/thể tích từ kích thước ảnh. Không tự đặt 100 g,
    1 kg, 1 lít, hay hạn sử dụng nếu không nhìn thấy rõ. Nếu không đếm được,
    để cả quantity và unit là null. Số lượng phải là số dương.
11. Với nguyên liệu đóng gói, chỉ ghi tên thực phẩm khi nhãn hoặc phần bên
    trong đủ rõ để nhận diện. Không coi chữ quảng cáo trên bao bì là thực phẩm.

Cấu trúc:
{{"ingredients": [{{"name": "Cà chua", "category": "vegetable", "confidence": 92,
"quantity": 3, "unit": "quả"}}, {{"name": "Rau xanh", "category": "vegetable",
"confidence": 55, "quantity": null, "unit": null}}]}}
"""


class OpenAiVisionClient:
    """Nhận diện nguyên liệu bằng khả năng đọc ảnh của GPT."""

    def __init__(self) -> None:
        self.client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            timeout=settings.OPENAI_TIMEOUT_SECONDS,
        )

    @staticmethod
    def buildPrompt() -> str:
        categories = ", ".join(item.value for item in IngredientCategory)
        return VISION_PROMPT.format(categories=categories)

    async def detectIngredients(
        self,
        imageBytes: bytes,
        contentType: str,
    ) -> list[DetectedIngredient]:

        # GPT nhận ảnh dưới dạng data URL base64
        encoded = base64.b64encode(imageBytes).decode("utf-8")
        dataUrl = f"data:{contentType};base64,{encoded}"

        try:
            completion = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                response_format={"type": "json_object"},
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": self.buildPrompt()},
                            {"type": "image_url", "image_url": {"url": dataUrl, "detail": "high"}},
                        ],
                    }
                ],
            )
        except OpenAIError as error:
            logger.error("Gọi OpenAI Vision thất bại: %s", error)
            raise BadRequestError(PantryError.VISION_UNAVAILABLE) from error

        rawText = completion.choices[0].message.content or "{}"

        try:
            payload = json.loads(rawText)
        except ValueError as error:
            logger.error("Vision trả về JSON hỏng: %s", rawText[:500])
            raise BadRequestError(PantryError.VISION_UNAVAILABLE) from error

        detected: list[DetectedIngredient] = []

        for item in payload.get("ingredients", []):
            try:
                detected.append(DetectedIngredient.model_validate(item))
            except ValidationError as error:
                # Số lượng AI sai định dạng không nên làm mất tên nguyên liệu.
                if isinstance(item, dict):
                    withoutQuantity = {**item, "quantity": None, "unit": None}
                    try:
                        detected.append(DetectedIngredient.model_validate(withoutQuantity))
                        continue
                    except ValidationError:
                        pass
                logger.warning("Bỏ qua 1 nguyên liệu lệch schema: %s", error)

        return detected
