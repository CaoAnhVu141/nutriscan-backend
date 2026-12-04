from typing import Annotated

from fastapi import Depends

from app.common.dependency import CurrentUserId
from app.modules.user.entity.User import User
from app.modules.user.service.UserService import UserServiceDep


async def getCurrentUser(userId: CurrentUserId, service: UserServiceDep) -> User:
    return await service.getById(userId)


CurrentUser = Annotated[User, Depends(getCurrentUser)]
