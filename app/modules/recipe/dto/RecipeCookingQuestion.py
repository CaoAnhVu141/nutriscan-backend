from typing import Literal

from pydantic import BaseModel, Field


class CookingChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=800)


class RecipeCookingQuestion(BaseModel):
    stepNumber: int = Field(ge=1)
    servings: int = Field(ge=1, le=20)
    question: str = Field(min_length=1, max_length=500)
    history: list[CookingChatTurn] = Field(default_factory=list, max_length=6)


class RecipeCookingAnswer(BaseModel):
    answer: str = Field(min_length=1, max_length=2000)
