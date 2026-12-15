from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import Base, TimestampMixin
from app.modules.user.enums.AuthProvider import AuthProvider

if TYPE_CHECKING:
    from app.modules.user.entity.UserFavoriteCuisine import UserFavoriteCuisine
    from app.modules.user.entity.UserIngredientRestriction import UserIngredientRestriction
    from app.modules.user.entity.UserProfile import UserProfile


class User(Base, TimestampMixin):

    __tablename__ = "users"

    __table_args__ = (
        UniqueConstraint(
            "provider",
            "external_account_id",
            name="uq_users_provider_external_account_id",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashedPassword: Mapped[str | None] = mapped_column("hashed_password", String(255))
    fullName: Mapped[str | None] = mapped_column("full_name", String(120))
    avatarUrl: Mapped[str | None] = mapped_column("avatar_url", Text)

    provider: Mapped[AuthProvider] = mapped_column(
        Enum(AuthProvider, name="auth_provider"), default=AuthProvider.LOCAL, nullable=False
    )
    externalAccountId: Mapped[str | None] = mapped_column("external_account_id", String(255))
    isActive: Mapped[bool] = mapped_column("is_active", Boolean, default=True, nullable=False)

    # --- Quan hệ ---
    profile: Mapped["UserProfile"] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        uselist=False,
        lazy="selectin",
    )
    restrictions: Mapped[list["UserIngredientRestriction"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )
    favoriteCuisines: Mapped[list["UserFavoriteCuisine"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email}>"
