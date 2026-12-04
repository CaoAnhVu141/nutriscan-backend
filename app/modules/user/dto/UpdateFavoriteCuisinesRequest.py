from pydantic import BaseModel, Field


class UpdateFavoriteCuisinesRequest(BaseModel):

    cuisineNames: list[str] = Field(default_factory=list, max_length=50)
