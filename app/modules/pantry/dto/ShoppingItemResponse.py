
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.modules.pantry.enums.ShoppingItemStatus import (
    ShoppingItemStatus,
)


class ShoppingItemResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    userId: int
    name: str
    quantity: Decimal
    unit: str
    status: ShoppingItemStatus
    createdAt: datetime
    updatedAt: datetime
