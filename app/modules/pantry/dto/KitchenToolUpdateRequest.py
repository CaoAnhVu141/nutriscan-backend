
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from app.modules.pantry.enums.KitchenToolType import KitchenToolType


class KitchenToolUpdateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )

    toolType: KitchenToolType | None = None

    @model_validator(mode="after")
    def rejectNullForProvidedFields(self):
        for fieldName in self.model_fields_set:
            if getattr(self, fieldName) is None:
                raise ValueError(
                    f"{fieldName} không được là null"
                )

        return self
