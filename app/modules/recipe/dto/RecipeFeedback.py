from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Rating = Literal["good", "difficult", "dislike"]
Reason = Literal["too_spicy", "taste", "ingredient", "time", "other"]


class RecipeFeedbackRequest(BaseModel):
    rating: Rating
    reason: Reason | None = None
    note: str | None = Field(default=None, max_length=200)

    @field_validator("note")
    @classmethod
    def clean_note(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None

    @model_validator(mode="after")
    def validate_reason(self):
        allowed: dict[str, set[str]] = {
            "good": {"taste", "ingredient", "time"},
            "difficult": {"time", "ingredient", "other"},
            "dislike": {"too_spicy", "taste", "ingredient", "other"},
        }
        if self.reason is not None and self.reason not in allowed[self.rating]:
            raise ValueError("Lý do không phù hợp với đánh giá")
        return self


class RecipeFeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    recipeId: int
    rating: Rating
    reason: Reason | None
    note: str | None
    updatedAt: datetime


class MyRecipeFeedbackResponse(BaseModel):
    feedback: RecipeFeedbackResponse | None


class FeedbackMemory(BaseModel):
    rating: Rating
    reason: Reason | None = None
    title: str
    cuisine: str | None = None
    difficulty: str
    minutes: int | None = None
    ingredients: list[str] = Field(default_factory=list)
    note: str | None = None
