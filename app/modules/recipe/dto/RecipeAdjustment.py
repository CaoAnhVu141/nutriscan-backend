from pydantic import BaseModel, Field

from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe


class RecipeAdjustmentRequest(BaseModel):
    situation: str = Field(min_length=1, max_length=120)
    servings: int = Field(ge=1, le=20)


class RecipeAdjustmentResponse(GeneratedRecipe):
    adjustment: str = Field(min_length=1, max_length=120)
