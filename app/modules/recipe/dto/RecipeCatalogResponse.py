from typing import Literal

from pydantic import BaseModel, Field


class RecipeCatalogItem(BaseModel):
    id: str
    name: str
    description: str
    imageUrl: str | None = None
    minutes: int = Field(ge=1)
    servings: int = Field(ge=1)
    category: list[Literal["quick", "vegetarian", "protein"]]
    ingredients: list[str]
    steps: list[str]
    tone: Literal["sage", "peach", "gold"]
