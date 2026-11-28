from pydantic import BaseModel


class TokenResponse(BaseModel):
    accessToken: str
    refreshToken: str
    tokenType: str = "Bearer"
    expiresIn: int      # access token sống bao nhiêu giây