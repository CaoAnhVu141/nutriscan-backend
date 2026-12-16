from fastapi import APIRouter, status
from app.modules.auth.dto.GoogleLoginRequest import GoogleLoginRequest

from app.common.dto.ApiResponse import ApiResponse
from app.modules.auth.dto.LoginRequest import LoginRequest
from app.modules.auth.dto.RefreshTokenRequest import RefreshTokenRequest
from app.modules.auth.dto.RegisterRequest import RegisterRequest
from app.modules.auth.dto.TokenResponse import TokenResponse
from app.modules.auth.enums.AuthSuccess import AuthSuccess
from app.modules.auth.service.AuthService import AuthServiceDep
from app.modules.user.dto.UserResponse import UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=ApiResponse[UserResponse],
    summary="Đăng ký tài khoản",
)
async def register(payload: RegisterRequest, service: AuthServiceDep):
    user = await service.register(payload)
    return ApiResponse.ok(UserResponse.model_validate(user), AuthSuccess.REGISTERED)


@router.post(
    "/login",
    response_model=ApiResponse[TokenResponse],
    summary="Đăng nhập bằng email + mật khẩu",
)
async def login(payload: LoginRequest, service: AuthServiceDep):
    tokens = await service.login(payload)
    return ApiResponse.ok(tokens, AuthSuccess.LOGGED_IN)


@router.post(
    "/refresh",
    response_model=ApiResponse[TokenResponse],
    summary="Làm mới access token",
)
async def refresh(payload: RefreshTokenRequest, service: AuthServiceDep):
    tokens = await service.refresh(payload.refreshToken)
    return ApiResponse.ok(tokens, AuthSuccess.TOKEN_REFRESHED)
@router.post(
    "/google",
    response_model=ApiResponse[TokenResponse],
    summary="Đăng nhập và đăng ký bằng Google",
)
async def loginGoogle(
    payload: GoogleLoginRequest,
    authService: AuthServiceDep,
):
    tokens = await authService.loginGoogle(payload)
    return ApiResponse.ok(tokens, AuthSuccess.LOGGED_IN)
