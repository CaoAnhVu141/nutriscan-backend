from typing import Annotated

from fastapi import Depends
from sqlalchemy import select

from app.common.dependency import DbSession
from app.modules.user.entity.User import User
from app.modules.user.enums.AuthProvider import AuthProvider


class UserRepository:

    def __init__(self, db: DbSession) -> None:
        self.db = db

    async def findById(self, userId: int) -> User | None:
        return await self.db.get(User, userId)

    async def findByEmail(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def findByGoogleId(self, googleId: str) -> User | None:
        stmt = select(User).where(
            User.provider == AuthProvider.GOOGLE,
            User.externalAccountId == googleId,
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def existsByEmail(self, email: str) -> bool:
        stmt = select(User.id).where(User.email == email)
        return (await self.db.execute(stmt)).first() is not None

    async def save(self, user: User) -> User:
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def deleteRestrictions(self, user: User) -> None:
        user.restrictions.clear()

    async def deleteFavoriteCuisines(self, user: User) -> None:
        user.favoriteCuisines.clear()

    async def flush(self) -> None:
        await self.db.flush()


UserRepositoryDep = Annotated[UserRepository, Depends(UserRepository)]
