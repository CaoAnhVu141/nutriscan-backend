from decimal import Decimal
from datetime import date
from typing import Literal

from pydantic import BaseModel


class PantryStockItem(BaseModel):
    id: int | None = None
    name: str
    quantity: Decimal
    unit: str
    expiryDate: date | None = None


class IngredientAvailability(BaseModel):
    name: str
    status: Literal["enough", "insufficient", "missing", "unknown"]
    requiredQuantity: Decimal | None = None
    availableQuantity: Decimal | None = None
    missingQuantity: Decimal | None = None
    unit: str | None = None
