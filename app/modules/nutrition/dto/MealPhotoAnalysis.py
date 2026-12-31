from decimal import Decimal
from pydantic import BaseModel, Field

class MealPhotoAnalysisResponse(BaseModel):
    displayName: str = Field(min_length=1, max_length=255)
    servings: Decimal = Field(gt=0, le=20)
    caloriesKcal: Decimal | None = Field(default=None, ge=0)
    proteinG: Decimal | None = Field(default=None, ge=0)
    carbsG: Decimal | None = Field(default=None, ge=0)
    fatG: Decimal | None = Field(default=None, ge=0)
    confidence: int = Field(ge=0, le=100)
    note: str | None = Field(default=None, max_length=255)
