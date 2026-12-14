import json

from app.modules.recipe.integration.RecipeGenerationInput import (
    RecipeGenerationInput,
)

SYSTEM_PROMPT = """\
Bạn là đầu bếp người Việt, chuyên gợi ý món ăn gia đình từ nguyên liệu sẵn có.

Quy tắc bắt buộc:
1. CHỈ trả về JSON hợp lệ, không kèm giải thích, không bọc trong markdown.
2. Ưu tiên tối đa nguyên liệu người dùng đang có. Được phép thêm nguyên liệu
   mới nhưng phải là đồ phổ biến, dễ mua ở chợ/siêu thị Việt Nam.
3. TUYỆT ĐỐI không dùng nguyên liệu nằm trong danh sách dị ứng, kể cả lượng nhỏ
   hay ở dạng gia vị, nước dùng.
4. Hạn chế tối đa nguyên liệu trong danh sách không thích.
5. Chỉ dùng dụng cụ người dùng đang có.
6. Mỗi món phải có ít nhất 3 bước nấu, viết bằng tiếng Việt, rõ ràng, có thể
   làm theo được.
7. estimatedCost tính bằng VND cho toàn bộ món (không phải mỗi khẩu phần).
"""

JSON_SCHEMA_HINT = """\
Trả về đúng cấu trúc sau:

{
  "recipes": [
    {
      "title": "Tên món",
      "description": "Mô tả ngắn 1-2 câu",
      "cuisine": "vietnamese",
      "difficulty": "easy | medium | hard",
      "servings": 2,
      "prepMinutes": 10,
      "cookMinutes": 20,
      "estimatedCost": 65000,
      "requiredTools": ["chảo", "bếp"],
      "ingredients": [
        {"name": "Thịt bò", "quantity": 300, "unit": "g", "note": "thái mỏng"}
      ],
      "steps": [
        {"stepNumber": 1, "instruction": "Ướp thịt 10 phút", "durationMinutes": 10}
      ]
    }
  ]
}
"""


class RecipePromptBuilder:
    """Dựng prompt gửi cho LLM từ RecipeGenerationInput."""

    @staticmethod
    def formatList(values: list[str], emptyText: str) -> str:
        return ", ".join(values) if values else emptyText

    @classmethod
    def buildUserPrompt(cls, generationInput: RecipeGenerationInput) -> str:
        lines = [
            f"Hãy gợi ý {generationInput.recipeCount} món ăn khác nhau "
            f"cho {generationInput.servings} người.",
            "",
            "Nguyên liệu đang có: "
            + cls.formatList(generationInput.availableIngredients, "không có gì"),
            "Dụng cụ đang có: "
            + cls.formatList(generationInput.availableTools, "bếp cơ bản"),
            "Nguyên liệu DỊ ỨNG (cấm tuyệt đối): "
            + cls.formatList(generationInput.allergicIngredients, "không có"),
            "Nguyên liệu không thích: "
            + cls.formatList(generationInput.dislikedIngredients, "không có"),
            "Ẩm thực yêu thích: "
            + cls.formatList(generationInput.favoriteCuisines, "không ưu tiên gì"),
        ]

        if generationInput.spiceLevel is not None:
            lines.append(f"Mức độ cay mong muốn: {generationInput.spiceLevel.value}")

        if generationInput.dietStyle is not None:
            lines.append(f"Chế độ ăn: {generationInput.dietStyle.value}")

        if generationInput.budgetPerMeal is not None:
            lines.append(
                f"Ngân sách tối đa mỗi bữa: "
                f"{int(generationInput.budgetPerMeal):,} VND".replace(",", ".")
            )

        lines.extend(["", JSON_SCHEMA_HINT])

        return "\n".join(lines)

    @classmethod
    def buildMessages(
        cls,
        generationInput: RecipeGenerationInput,
    ) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": cls.buildUserPrompt(generationInput)},
        ]

    @staticmethod
    def parseResponseText(rawText: str) -> list[dict]:
        """
        Bóc danh sách công thức từ text LLM trả về.
        Có model vẫn bọc trong ```json dù đã dặn, nên gỡ sẵn ở đây.
        """
        text = rawText.strip()

        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
            text = text.strip()

        payload = json.loads(text)

        if isinstance(payload, list):
            return payload

        return payload.get("recipes", [])
