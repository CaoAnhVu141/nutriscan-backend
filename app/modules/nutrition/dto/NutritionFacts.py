from decimal import Decimal

from pydantic import BaseModel, Field


class NutritionFacts(BaseModel):
    """Giá trị dinh dưỡng của một nguyên liệu, tính trên 100g."""

    caloriesKcal: Decimal = Field(ge=0)
    proteinG: Decimal = Field(ge=0)
    carbsG: Decimal = Field(ge=0)
    fatG: Decimal = Field(ge=0)


class RecipeNutrition(BaseModel):
    """Tổng dinh dưỡng của một công thức, đã chia theo khẩu phần."""

    caloriesPerServing: Decimal = Field(ge=0)
    proteinG: Decimal = Field(ge=0)
    carbsG: Decimal = Field(ge=0)
    fatG: Decimal = Field(ge=0)

    # Tính được bao nhiêu phần trăm số nguyên liệu. Dưới 50% thì con số
    # chỉ mang tính tham khảo, FE nên hiện cảnh báo.
    coveragePercent: int = Field(ge=0, le=100)
    skippedIngredients: list[str] = Field(default_factory=list)
