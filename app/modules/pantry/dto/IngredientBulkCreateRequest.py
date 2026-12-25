from pydantic import BaseModel, Field

from app.modules.pantry.dto.IngredientCreateRequest import IngredientCreateRequest


class IngredientBulkItemRequest(IngredientCreateRequest):
    mergeIntoId: int | None = Field(default=None, gt=0)


class IngredientBulkCreateRequest(BaseModel):

    ingredients: list[IngredientBulkItemRequest] = Field(min_length=1, max_length=50)
