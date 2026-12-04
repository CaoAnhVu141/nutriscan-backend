from fastapi import APIRouter

from app.common.dependency import CurrentUserId
from app.common.dto.ApiResponse import ApiResponse
from app.modules.user.dto.UpdateFavoriteCuisinesRequest import UpdateFavoriteCuisinesRequest
from app.modules.user.dto.UpdateRestrictionsRequest import UpdateRestrictionsRequest
from app.modules.user.dto.UpdateUserProfileRequest import UpdateUserProfileRequest
from app.modules.user.dto.UpdateUserRequest import UpdateUserRequest
from app.modules.user.dto.UserResponse import UserResponse
from app.modules.user.enums.UserSuccess import UserSuccess
from app.modules.user.service.UserService import UserServiceDep


router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=ApiResponse[UserResponse], summary="Xem hồ sơ của tôi")
async def getMe(userId: CurrentUserId, service: UserServiceDep):
    user = await service.getUserById(userId)
    return ApiResponse.ok(UserResponse.model_validate(user))


@router.patch("/me", response_model=ApiResponse[UserResponse], summary="Sửa thông tin tài khoản")
async def updateMe(payload: UpdateUserRequest, userId: CurrentUserId, service: UserServiceDep):
    user = await service.updateUserAccount(userId, payload)
    return ApiResponse.ok(UserResponse.model_validate(user), UserSuccess.PROFILE_UPDATED)



@router.patch(
    "/me/profile",
    response_model=ApiResponse[UserResponse],
    summary="Sửa hồ sơ cá nhân (thể trạng, khẩu vị, mục tiêu)",
)
async def updateMyProfile(
    payload: UpdateUserProfileRequest, userId: CurrentUserId, service: UserServiceDep
):
    user = await service.updateUserProfile(userId, payload)
    return ApiResponse.ok(UserResponse.model_validate(user), UserSuccess.PROFILE_UPDATED)


@router.put(
    "/me/restrictions",
    response_model=ApiResponse[UserResponse],
    summary="Cập nhật danh sách dị ứng / không thích",
)
async def updateMyRestrictions(
    payload: UpdateRestrictionsRequest, userId: CurrentUserId, service: UserServiceDep
):
    user = await service.replaceRestrictions(userId, payload)
    return ApiResponse.ok(UserResponse.model_validate(user), UserSuccess.PROFILE_UPDATED)


@router.put(
    "/me/cuisines",
    response_model=ApiResponse[UserResponse],
    summary="Cập nhật danh sách ẩm thực yêu thích",
)
async def updateMyCuisines(
    payload: UpdateFavoriteCuisinesRequest, userId: CurrentUserId, service: UserServiceDep
):
    user = await service.replaceFavoriteCuisines(userId, payload)
    return ApiResponse.ok(UserResponse.model_validate(user), UserSuccess.PROFILE_UPDATED)
