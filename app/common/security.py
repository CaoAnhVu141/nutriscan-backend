from datetime import datetime, timedelta, timezone
from typing import Any, Literal

import bcrypt
import jwt

from app.common.config import settings
from app.common.exception.base import UnauthorizedError

TokenType = Literal["access", "refresh"]

def hashPassword(rawPassword: str) -> str:
    return bcrypt.hashpw(rawPassword.encode(), bcrypt.gensalt()).decode()


def verifyPassword(rawPassword: str, hashedPassword: str) -> bool:
    return bcrypt.checkpw(rawPassword.encode(), hashedPassword.encode())


def createToken(subject: str | int, tokenType: TokenType = "access") -> str:
    now = datetime.now(timezone.utc)
    lifetime = (
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        if tokenType == "access"
        else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    payload = {"sub": str(subject), "type": tokenType, "iat": now, "exp": now + lifetime}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decodeToken(token: str, expectedType: TokenType = "access") -> dict[str, Any]:
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM]
        )
    except jwt.ExpiredSignatureError:
        raise UnauthorizedError("Token đã hết hạn", errorCode="TOKEN_EXPIRED") from None
    except jwt.InvalidTokenError:
        raise UnauthorizedError("Token không hợp lệ", errorCode="TOKEN_INVALID") from None

    if payload.get("type") != expectedType:
        raise UnauthorizedError("Sai loại token", errorCode="TOKEN_WRONG_TYPE")
    return payload