import unicodedata
from datetime import date, timedelta
from decimal import Decimal
from typing import Annotated

from fastapi import Depends

from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe, GeneratedRecipeIngredient
from app.modules.recipe.dto.IngredientAvailability import (
    IngredientAvailability,
    PantryStockItem,
)
from app.modules.recipe.dto.RecipeMatchResult import RecipeMatchResult
from app.modules.recipe.dto.RecipeFeedback import FeedbackMemory
from app.modules.recipe.enums.RecipeRejectReason import RecipeRejectReason
from app.modules.recipe.integration.RecipeGenerationInput import (
    RecipeGenerationInput,
)
from app.modules.recipe.service.RecipeProfileRules import (
    matches_allergen,
    matches_favorite_cuisine,
    violates_diet,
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


UNIT_FACTORS: dict[str, tuple[str, Decimal]] = {
    "g": ("mass", Decimal("1")),
    "kg": ("mass", Decimal("1000")),
    "ml": ("volume", Decimal("1")),
    "l": ("volume", Decimal("1000")),
    "lít": ("volume", Decimal("1000")),
}


def normalize_stock_name(value: str) -> str:
    # Giữ dấu tiếng Việt: "cá" không được khớp nhầm với "cà".
    return " ".join(value.strip().casefold().split())


def unit_spec(value: str) -> tuple[str, Decimal]:
    unit = " ".join(value.strip().casefold().split())
    # Đơn vị chưa biết chỉ so được với chính nó.
    return UNIT_FACTORS.get(unit, (f"unit:{unit}", Decimal("1")))


def check_ingredient_quantity(
    required: GeneratedRecipeIngredient,
    stock: list[PantryStockItem],
) -> IngredientAvailability:
    matching = [
        item for item in stock
        if normalize_stock_name(item.name) == normalize_stock_name(required.name)
    ]

    if not matching:
        return IngredientAvailability(
            name=required.name,
            status="missing",
            requiredQuantity=required.quantity,
            availableQuantity=Decimal("0"),
            missingQuantity=required.quantity,
            unit=required.unit,
        )

    if required.quantity is None or not required.unit:
        return IngredientAvailability(name=required.name, status="unknown")

    required_kind, required_factor = unit_spec(required.unit)
    compatible = [
        item for item in matching
        if unit_spec(item.unit)[0] == required_kind
    ]

    if not compatible:
        return IngredientAvailability(
            name=required.name,
            status="unknown",
            requiredQuantity=required.quantity,
            unit=required.unit,
        )

    available = sum(
        (
            item.quantity * unit_spec(item.unit)[1] / required_factor
            for item in compatible
        ),
        Decimal("0"),
    )
    shortage = max(Decimal("0"), required.quantity - available)

    # Nếu còn lô cùng tên nhưng đơn vị không quy đổi được, không kết luận
    # là thiếu bao nhiêu khi phần đã quy đổi vẫn chưa đủ.
    if shortage > 0 and len(compatible) != len(matching):
        status = "unknown"
        missing_quantity = None
    else:
        status = "enough" if shortage == 0 else "insufficient"
        missing_quantity = shortage

    return IngredientAvailability(
        name=required.name,
        status=status,
        requiredQuantity=required.quantity,
        availableQuantity=available,
        missingQuantity=missing_quantity,
        unit=required.unit,
    )


class RuleEngine:

    @staticmethod
    def feedbackPreferenceScore(recipe: GeneratedRecipe, history: list[FeedbackMemory]) -> int:
        """Tín hiệu mềm; không thay thế các luật dị ứng/chế độ ăn."""
        title = normalize_stock_name(recipe.title)
        cuisine = normalize_stock_name(recipe.cuisine or "")
        ingredient_names = {normalize_stock_name(item.name) for item in recipe.ingredients}
        minutes = (recipe.prepMinutes or 0) + (recipe.cookMinutes or 0)
        score = 0
        for item in history:
            same_title = title == normalize_stock_name(item.title)
            same_cuisine = bool(cuisine) and cuisine == normalize_stock_name(item.cuisine or "")
            if item.rating == "good":
                if same_title:
                    score += 8
                elif same_cuisine:
                    score += 3
                liked = {normalize_stock_name(name) for name in item.ingredients}
                if len(ingredient_names & liked) >= 2:
                    score += 3
            elif item.rating == "dislike":
                if same_title:
                    score -= 35
                if item.reason == "too_spicy" and any("ớt" in name.split() for name in ingredient_names):
                    score -= 8
            elif item.rating == "difficult":
                if recipe.difficulty == "hard":
                    score -= 8
                elif recipe.difficulty == "medium":
                    score -= 3
                if item.minutes is not None and minutes > item.minutes:
                    score -= 4
        return max(-40, min(12, score))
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
        left = cls.normalizeName(candidate)
        right = cls.normalizeName(target)

        if not left or not right:
            return False

        return left in right or right in left

    @classmethod
    def findMatches(cls, names: list[str], pool: list[str]) -> list[str]:
        return [
            name
            for name in names
            if any(cls.isMatched(name, item) for item in pool)
        ]

    @classmethod
    def isBasicTool(cls, tool: str) -> bool:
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
        allergens = [
            item.name for item in recipe.ingredients
            if any(
                matches_allergen(text, allergen)
                for text in (item.name, item.note or "")
                if text
                for allergen in generationInput.allergicIngredients
            )
        ]
        allergen_in_steps = any(
            matches_allergen(step.instruction, allergen)
            for step in recipe.steps
            for allergen in generationInput.allergicIngredients
        )
        if allergens or allergen_in_steps:
            return RecipeMatchResult(
                recipe=recipe,
                matchScore=0,
                missingIngredients=ingredientNames,
                isRejected=True,
                rejectReason=RecipeRejectReason.ALLERGEN,
            )

        if violates_diet(recipe, generationInput.dietStyle):
            return RecipeMatchResult(
                recipe=recipe,
                matchScore=0,
                isRejected=True,
                rejectReason=RecipeRejectReason.DIET_STYLE,
            )

        excluded_names = {
            normalize_stock_name(name) for name in generationInput.excludedIngredients
        }
        selected_names = {
            normalize_stock_name(item.name) for item in generationInput.pantryStock
        }

        def uses_excluded(name: str) -> bool:
            candidate = normalize_stock_name(name)
            if candidate in selected_names:
                return False
            return any(
                candidate == excluded
                or candidate.startswith(excluded + " ")
                or candidate.endswith(" " + excluded)
                or excluded.startswith(candidate + " ")
                or excluded.endswith(" " + candidate)
                for excluded in excluded_names
            )

        excluded_used = [
            name for name in ingredientNames
            if uses_excluded(name)
        ]
        if excluded_used:
            return RecipeMatchResult(
                recipe=recipe,
                matchScore=0,
                isRejected=True,
                rejectReason=RecipeRejectReason.UNSELECTED_INGREDIENT,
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

        # Luật 3 — ngân sách
        budgetLimit: Decimal | None = None
        if generationInput.budgetPerMeal is not None:
            budgetLimit = Decimal(str(generationInput.budgetPerMeal)) * recipe.servings

        isOverBudget = False
        if budgetLimit is not None and recipe.estimatedCost is not None:
            if recipe.estimatedCost > budgetLimit * BUDGET_HARD_LIMIT_RATIO:
                return RecipeMatchResult(
                    recipe=recipe,
                    matchScore=0,
                    isRejected=True,
                    rejectReason=RecipeRejectReason.OVER_BUDGET,
                )
            isOverBudget = recipe.estimatedCost > budgetLimit

        # Luật 4 — chỉ tính là có khi số lượng thực trong tủ đủ cho công thức.
        availability = [
            check_ingredient_quantity(item, generationInput.pantryStock)
            for item in recipe.ingredients
        ]
        available = [item.name for item in availability if item.status == "enough"]
        missing = [
            item.name
            for item in availability
            if item.status in ("missing", "insufficient")
        ]
        unknown = [item.name for item in availability if item.status == "unknown"]
        today = date.today()
        deadline = today + timedelta(days=3)
        expiring_names = {
            normalize_stock_name(item.name)
            for item in generationInput.pantryStock
            if item.expiryDate is not None and today <= item.expiryDate <= deadline
        }
        expiring_used = [
            item.name for item, checked in zip(recipe.ingredients, availability)
            if checked.status == "enough"
            and normalize_stock_name(item.name) in expiring_names
        ]

        # Luật 5 — nguyên liệu không thích: chỉ trừ điểm
        disliked = [
            name for name in ingredientNames
            if any(matches_allergen(name, item) for item in generationInput.dislikedIngredients)
        ]

        score = BASE_SCORE
        score -= len(missing) * PENALTY_MISSING_INGREDIENT
        score -= len(unknown) * 6
        score -= len(disliked) * PENALTY_DISLIKED
        if isOverBudget:
            score -= PENALTY_OVER_BUDGET
        score += min(0, cls.feedbackPreferenceScore(recipe, generationInput.feedbackHistory))

        return RecipeMatchResult(
            recipe=recipe,
            matchScore=max(0, min(100, score)),
            availableIngredients=available,
            missingIngredients=missing,
            unknownIngredients=unknown,
            expiringIngredientsUsed=expiring_used,
            ingredientAvailability=availability,
            dislikedUsed=disliked,
            isRejected=False,
        )

    @classmethod
    def evaluateAll(
        cls,
        recipes: list[GeneratedRecipe],
        generationInput: RecipeGenerationInput,
    ) -> list[RecipeMatchResult]:
        """Chấm toàn bộ, giữ cả món bị loại — hữu ích khi debug prompt."""
        return [cls.evaluateRecipe(recipe, generationInput) for recipe in recipes]

    @classmethod
    def filterRecipes(
        cls,
        recipes: list[GeneratedRecipe],
        generationInput: RecipeGenerationInput,
    ) -> list[RecipeMatchResult]:
        """Chỉ giữ món hợp lệ, món khớp nhất xếp lên đầu."""
        accepted = [
            result
            for result in cls.evaluateAll(recipes, generationInput)
            if not result.isRejected
        ]
        return sorted(
            accepted,
            key=lambda result: (
                result.matchScore,
                cls.feedbackPreferenceScore(result.recipe, generationInput.feedbackHistory),
                matches_favorite_cuisine(result.recipe, generationInput.favoriteCuisines),
                len(result.expiringIngredientsUsed),
            ),
            reverse=True,
        )


RuleEngineDep = Annotated[RuleEngine, Depends(RuleEngine)]
