
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.pantry.enums.ShoppingItemStatus import (
    ShoppingItemStatus,
)


class ShoppingItemCreateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Tên sản phẩm cần mua",
    )

    quantity: Decimal = Field(
        ...,
        gt=0,
        max_digits=12,
        decimal_places=3,
        description="Số lượng cần mua",
    )

    unit: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Đơn vị tính",
    )

    status: ShoppingItemStatus = Field(
        default=ShoppingItemStatus.PENDING,
        description="Trạng thái mua hàng",
    )
