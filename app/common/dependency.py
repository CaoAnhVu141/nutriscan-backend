from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.database import getDb
from app.modules.auth.enums.TokenError import TokenError
from app.common.exception.base import UnauthorizedError
from app.common.security import decodeToken

bearerScheme = HTTPBearer(auto_error=False)

DbSession = Annotated[AsyncSession, Depends(getDb)]


async def getCurrentUserId(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearerScheme)],
) -> int:
    if credentials is None:
        raise UnauthorizedError(TokenError.TOKEN_MISSING)

    payload = decodeToken(credentials.credentials, expectedType="access")
    return int(payload["sub"])


CurrentUserId = Annotated[int, Depends(getCurrentUserId)]
