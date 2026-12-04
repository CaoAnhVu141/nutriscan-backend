from pydantic import BaseModel, Field


class UpdateUserRequest(BaseModel):

    fullName: str | None = Field(default=None, max_length=120)
    avatarUrl: str | None = Field(default=None, max_length=500)
