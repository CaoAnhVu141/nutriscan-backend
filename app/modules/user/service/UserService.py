from typing import Annotated

from fastapi import Depends

from app.common.exception.base import NotFoundError
from app.modules.user.dto.UpdateFavoriteCuisinesRequest import UpdateFavoriteCuisinesRequest
from app.modules.user.dto.UpdateRestrictionsRequest import UpdateRestrictionsRequest
from app.modules.user.dto.UpdateUserProfileRequest import UpdateUserProfileRequest
from app.modules.user.dto.UpdateUserRequest import UpdateUserRequest
from app.modules.user.entity.User import User
from app.modules.user.entity.UserFavoriteCuisine import UserFavoriteCuisine
from app.modules.user.entity.UserIngredientRestriction import UserIngredientRestriction
from app.modules.user.entity.UserProfile import UserProfile
from app.modules.user.enums.UserError import UserError
from app.modules.user.repository.UserRepository import UserRepositoryDep

class UserService:
    def __init__(self, userRepository: UserRepositoryDep) -> None:
        self.userRepository = userRepository


    async def getUserById(self, userId: int) -> User:
        user = await self.userRepository.findById(userId)
        if user is None:
            raise NotFoundError(UserError.USER_NOT_FOUND)
        return user

    async def updateUserAccount(self, userId: int, payload: UpdateUserRequest) -> User:
        user = await self.getUserById(userId)

        # exclude_unset: chỉ đổi field client thực sự gửi lên,
        # field không gửi thì giữ nguyên (khác với gửi null = xoá giá trị)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(user, field, value)

        return await self.userRepository.save(user)


    async def updateUserProfile(self, userId: int, payload: UpdateUserProfileRequest) -> User:
        user = await self.getUserById(userId)
        if user.profile is None:
            user.profile = UserProfile()

        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(user.profile, field, value)

        return await self.userRepository.save(user)


    async def replaceRestrictions(
        self, userId: int, payload: UpdateRestrictionsRequest
    ) -> User:
        user = await self.getUserById(userId)

        user.restrictions.clear()
        await self.userRepository.flush()
        for item in payload.items:
            user.restrictions.append(
                UserIngredientRestriction(
                    ingredientName=item.ingredientName.strip(),
                    restrictionType=item.restrictionType,
                )
            )

        return await self.userRepository.save(user)

    async def replaceFavoriteCuisines(
        self, userId: int, payload: UpdateFavoriteCuisinesRequest
    ) -> User:
        user = await self.getUserById(userId)

        user.favoriteCuisines.clear()
        await self.userRepository.flush()
        for name in payload.cuisineNames:
            user.favoriteCuisines.append(UserFavoriteCuisine(cuisineName=name.strip()))

        return await self.userRepository.save(user)

UserServiceDep = Annotated[UserService, Depends(UserService)]

