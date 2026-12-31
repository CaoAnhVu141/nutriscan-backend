from pydantic import BaseModel, Field


class RecipeGenerateRequest(BaseModel):

    servings: int = Field(default=2, ge=1, le=20)
    recipeCount: int = Field(default=3, ge=1, le=5)

    # Nguyên liệu nhập thêm ngoài tủ (ví dụ vừa đi chợ, chưa kịp thêm vào tủ)
    extraIngredients: list[str] = Field(default_factory=list, max_length=20)

    # None giữ tương thích với client cũ; [] nghĩa là chưa chọn nguyên liệu.
    selectedIngredientIds: list[int] | None = Field(default=None, max_length=500)
    naturalLanguageRequest: str | None = Field(default=None, max_length=300)
