
from datetime import date
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from app.modules.pantry.enums.IngredientCategory import IngredientCategory


class IngredientUpdateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )

    quantity: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=3,
    )

    unit: str | None = Field(
        default=None,
        min_length=1,
        max_length=50,
    )

    expiryDate: date | None = None

    category: IngredientCategory | None = None

    @model_validator(mode="after")
    def rejectNullForProvidedFields(self):
        for fieldName in self.model_fields_set:
            if getattr(self, fieldName) is None:
                raise ValueError(
                    f"{fieldName} không được là null"
                )

        return self
