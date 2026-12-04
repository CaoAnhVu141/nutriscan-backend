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


