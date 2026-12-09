from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.common.exception.base import ForbiddenError, UnauthorizedError
from app.common.security import decodeToken
from app.modules.auth.enums.AuthError import AuthError
from app.modules.auth.enums.TokenError import TokenError
from app.modules.user.entity.User import User
from app.modules.user.repository.UserRepository import UserRepositoryDep

bearerScheme = HTTPBearer(auto_error=False)


async def getCurrentUser(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearerScheme),
    ],
    userRepository: UserRepositoryDep,
) -> User:

    if credentials is None:
        raise UnauthorizedError(TokenError.TOKEN_INVALID)

    payload = decodeToken(
        credentials.credentials,
        expectedType="access",
    )

    try:
        userId = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        raise UnauthorizedError(TokenError.TOKEN_INVALID) from None

    user = await userRepository.findById(userId)

    if user is None:
        raise UnauthorizedError(AuthError.INVALID_CREDENTIALS)

    if not user.isActive:
        raise ForbiddenError(AuthError.ACCOUNT_DISABLED)

    return user


CurrentUser = Annotated[User, Depends(getCurrentUser)]