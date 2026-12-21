from decimal import Decimal

from pydantic import BaseModel, Field, model_validator

from app.modules.pantry.enums.IngredientCategory import IngredientCategory


class DetectedIngredient(BaseModel):

    name: str = Field(min_length=1, max_length=255)
    category: IngredientCategory = IngredientCategory.OTHER

    # 0-100. Dưới 60 thì FE nên bỏ tick sẵn, bắt user tự chọn
    confidence: int = Field(default=0, ge=0, le=100)
    quantity: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=3)
    unit: str | None = Field(default=None, min_length=1, max_length=30)

    @model_validator(mode="after")
    def requireQuantityAndUnitTogether(self):
        if (self.quantity is None) != (self.unit is None):
            self.quantity = None
            self.unit = None
        return self


class ScanResultResponse(BaseModel):
    detectedIngredients: list[DetectedIngredient] = Field(default_factory=list)
    totalDetected: int = 0
