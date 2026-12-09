
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.modules.pantry.enums.IngredientCategory import IngredientCategory


class IngredientResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    userId: int
    name: str
    quantity: Decimal
    unit: str
    expiryDate: date
    category: IngredientCategory
    createdAt: datetime
    updatedAt: datetime
