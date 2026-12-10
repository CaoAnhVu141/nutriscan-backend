
from pydantic import BaseModel, ConfigDict, Field

from app.modules.pantry.enums.KitchenToolType import KitchenToolType


class KitchenToolCreateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Tên dụng cụ nhà bếp",
    )

    toolType: KitchenToolType = Field(
        ...,
        description="Loại dụng cụ nhà bếp",
    )
