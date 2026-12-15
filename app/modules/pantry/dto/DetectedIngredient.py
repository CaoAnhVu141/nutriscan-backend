from pydantic import BaseModel, Field

from app.modules.pantry.enums.IngredientCategory import IngredientCategory


class DetectedIngredient(BaseModel):

    name: str = Field(min_length=1, max_length=255)
    category: IngredientCategory = IngredientCategory.OTHER

    # 0-100. Dưới 60 thì FE nên bỏ tick sẵn, bắt user tự chọn
    confidence: int = Field(default=0, ge=0, le=100)


class ScanResultResponse(BaseModel):
    detectedIngredients: list[DetectedIngredient] = Field(default_factory=list)
    totalDetected: int = 0
