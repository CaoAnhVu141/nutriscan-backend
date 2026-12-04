from pydantic import BaseModel, Field

from app.modules.user.enums.RestrictionType import RestrictionType


class RestrictionItem(BaseModel):
    ingredientName: str = Field(min_length=1, max_length=100)
    restrictionType: RestrictionType = RestrictionType.DISLIKED


class UpdateRestrictionsRequest(BaseModel):

    items: list[RestrictionItem] = Field(default_factory=list, max_length=100)
