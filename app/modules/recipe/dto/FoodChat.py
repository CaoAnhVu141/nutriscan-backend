from typing import Literal
from pydantic import BaseModel, Field

class FoodChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=1200)

class FoodChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=800)
    history: list[FoodChatTurn] = Field(default_factory=list, max_length=10)

class FoodChatResponse(BaseModel):
    answer: str = Field(min_length=1, max_length=2500)
