
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

from app.modules.pantry.enums.IngredientCategory import IngredientCategory


class IngredientCreateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=150)
    quantity: Decimal = Field(gt=0, max_digits=12, decimal_places=3)
    unit: str = Field(min_length=1, max_length=30)
    expiryDate: date
    category: IngredientCategory
