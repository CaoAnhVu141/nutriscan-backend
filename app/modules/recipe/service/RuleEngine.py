import unicodedata
from decimal import Decimal
from typing import Annotated

from fastapi import Depends

from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe
from app.modules.recipe.dto.RecipeMatchResult import RecipeMatchResult
from app.modules.recipe.enums.RecipeRejectReason import RecipeRejectReason
from app.modules.recipe.integration.RecipeGenerationInput import (
    RecipeGenerationInput,
)

BASE_SCORE = 100

# Thiếu 1 nguyên liệu phải đi mua -> trừ điểm vừa phải
PENALTY_MISSING_INGREDIENT = 12

# Dùng nguyên liệu user không thích -> trừ nặng hơn, nhưng không loại
PENALTY_DISLIKED = 15

# Vượt ngân sách nhưng chưa quá đáng -> trừ nặng
PENALTY_OVER_BUDGET = 25

# Vượt quá 1.5 lần ngân sách thì loại thẳng, gợi ý cũng vô nghĩa
BUDGET_HARD_LIMIT_RATIO = Decimal("1.5")

# Dụng cụ cơ bản bếp nào cũng có, user không bao giờ nhập vào tủ dụng cụ.
# Không có danh sách này thì mọi món đều bị loại vì thiếu "bếp".
BASIC_TOOLS = (
    "bep",
    "dao",
    "thot",
    "bat",
    "dia",
    "to",
    "muong",
    "dua",
    "ro",
    "chen",
)


class RuleEngine:
    """
    Lọc và chấm điểm công thức LLM trả về theo điều kiện thực tế của user.

    Lý do vẫn phải kiểm tra lại dù prompt đã dặn: LLM không đảm bảo tuân thủ,
    đặc biệt là dị ứng. Đây là chốt chặn cuối, không được bỏ.
    """

    @staticmethod
    def normalizeName(value: str) -> str:
        """
        Chuẩn hoá tên nguyên liệu để so khớp: bỏ dấu, lowercase, gọn khoảng trắng.
        Nhờ vậy 'Thịt Bò' khớp được với 'thit bo'.
        """
        text = unicodedata.normalize("NFD", value.strip().lower())
        text = "".join(char for char in text if unicodedata.category(char) != "Mn")
        # đ/Đ không phải nguyên âm có dấu phụ nên NFD không tách được,
        # phải thay tay, nếu không 'đậu phộng' sẽ không khớp 'dau phong'
        text = text.replace("đ", "d")
        return " ".join(text.split())

    @classmethod
    def isMatched(cls, candidate: str, target: str) -> bool:
        """
        Khớp hai chiều: 'thịt bò' khớp với 'thịt bò thăn' và ngược lại.
        LLM hay viết tên dài hơn tên user nhập trong tủ.
        """
        left = cls.normalizeName(candidate)
        right = cls.normalizeName(target)

        if not left or not right:
            return False

        return left in right or right in left

    @classmethod
    def findMatches(cls, names: list[str], pool: list[str]) -> list[str]:
        """Những phần tử trong names tìm thấy ít nhất một cái khớp trong pool."""
        return [
            name
            for name in names
            if any(cls.isMatched(name, item) for item in pool)
        ]

    @classmethod
    def isBasicTool(cls, tool: str) -> bool:
        """Dụng cụ cơ bản thì mặc định coi như có, không bắt user phải khai."""
        normalized = cls.normalizeName(tool)
        return any(basic in normalized for basic in BASIC_TOOLS)

    @classmethod
    def evaluateRecipe(
        cls,
        recipe: GeneratedRecipe,
        generationInput: RecipeGenerationInput,
    ) -> RecipeMatchResult:

        ingredientNames = [item.name for item in recipe.ingredients]

        # Luật 1 — dị ứng: loại thẳng, không thương lượng
        allergens = cls.findMatches(
            ingredientNames, generationInput.allergicIngredients
        )
        if allergens:
            return RecipeMatchResult(
                recipe=recipe,
                matchScore=0,
                missingIngredients=ingredientNames,
                isRejected=True,
                rejectReason=RecipeRejectReason.ALLERGEN,
            )

        # Luật 2 — dụng cụ: thiếu dụng cụ bắt buộc thì không nấu được
        missingTools = [
            tool
            for tool in recipe.requiredTools
            if not cls.isBasicTool(tool)
            and not any(
                cls.isMatched(tool, owned)
                for owned in generationInput.availableTools
            )
        ]
        if missingTools:
            return RecipeMatchResult(
                recipe=recipe,
                matchScore=0,
                missingTools=missingTools,
                isRejected=True,
                rejectReason=RecipeRejectReason.MISSING_TOOL,
            )
