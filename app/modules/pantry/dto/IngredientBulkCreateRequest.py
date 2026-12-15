from pydantic import BaseModel, Field

from app.modules.pantry.dto.IngredientCreateRequest import IngredientCreateRequest


class IngredientBulkCreateRequest(BaseModel):

    ingredients: list[IngredientCreateRequest] = Field(min_length=1, max_length=50)
