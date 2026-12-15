from pydantic import BaseModel, Field

class GoogleLoginRequest(BaseModel):
    credential: str = Field(min_length=1, max_length=8192)
