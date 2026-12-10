
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modules.pantry.enums.KitchenToolType import KitchenToolType


class KitchenToolResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    userId: int
    name: str
    toolType: KitchenToolType
    createdAt: datetime
    updatedAt: datetime
