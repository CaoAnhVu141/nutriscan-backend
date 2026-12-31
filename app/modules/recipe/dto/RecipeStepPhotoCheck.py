from typing import Literal
from pydantic import BaseModel, Field

class RecipeStepPhotoCheckResponse(BaseModel):
    assessment: str = Field(min_length=1, max_length=800)
    status: Literal["in_progress", "nearly_ready", "needs_action", "unclear"]
    nextAction: str = Field(min_length=1, max_length=500)
    confidence: int = Field(ge=0, le=100)
    warning: str | None = Field(default=None, max_length=300)
