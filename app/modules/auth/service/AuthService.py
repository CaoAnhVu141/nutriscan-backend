from typing import Annotated

from fastapi import Depends

from app.common.config import settings
from app.common.exception.base import ConflictError, ForbiddenError, UnauthorizedError
from app.common.security import createToken, decodeToken, hashPassword, verifyPassword
from app.modules.auth.dto.LoginRequest import LoginRequest
from app.modules.auth.dto.RegisterRequest import RegisterRequest
from app.modules.auth.dto.TokenResponse import TokenResponse
from app.modules.auth.enums.AuthError import AuthError
from app.modules.user.entity.User import User
from app.modules.user.entity.UserProfile import UserProfile
from app.modules.user.enums.AuthProvider import AuthProvider
from app.modules.user.repository.UserRepository import UserRepositoryDep


class AuthService:

    def __init__(self, userRepository: UserRepositoryDep) -> None:
        self.userRepository  = userRepository


    async def register(self, payload: RegisterRequest) -> User:
        if await self.userRepository.existsByEmail(payload.email):
            raise ConflictError(AuthError.EMAIL_ALREADY_EXISTS)

        user = User(
            email=payload.email,
            hashedPassword=hashPassword(payload.password),
            fullName=payload.fullName,
            provider=AuthProvider.LOCAL,
            profile=UserProfile(),      # tạo sẵn hồ sơ rỗng, user cập nhật sau
        )
        return await self.userRepository.save(user)


    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self.userRepository.findByEmail(payload.email)
        if user is None:
            raise UnauthorizedError(AuthError.INVALID_CREDENTIALS)
        if user.hashedPassword is None:
            raise UnauthorizedError(AuthError.PASSWORD_NOT_SET)
        if not verifyPassword(payload.password, user.hashedPassword):
            raise UnauthorizedError(AuthError.INVALID_CREDENTIALS)
        if not user.isActive:
            raise ForbiddenError(AuthError.ACCOUNT_DISABLED)

        return self.issueTokens(user.id)

    async def refresh(self, refreshToken: str) -> TokenResponse:
        payload = decodeToken(refreshToken, expectedType="refresh")
        user = await self.userRepository.findById(int(payload["sub"]))

        if user is None:
            raise UnauthorizedError(AuthError.INVALID_CREDENTIALS)
        if not user.isActive:
            raise ForbiddenError(AuthError.ACCOUNT_DISABLED)

        return self.issueTokens(user.id)

    @staticmethod
    def issueTokens(userId: int) -> TokenResponse:
        return TokenResponse(
            accessToken=createToken(userId, "access"),
            refreshToken=createToken(userId, "refresh"),
            expiresIn=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )


AuthServiceDep = Annotated[AuthService, Depends(AuthService)]

