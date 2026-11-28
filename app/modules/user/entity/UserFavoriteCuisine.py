from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import Base

if TYPE_CHECKING:
    from app.modules.user.entity.User import User


class UserFavoriteCuisine(Base):

    __tablename__ = "user_favorite_cuisines"
    __table_args__ = (
        UniqueConstraint("user_id", "cuisine_name", name="uq_user_favorite_cuisine"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    userId: Mapped[int] = mapped_column(
        "user_id", ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    cuisineName: Mapped[str] = mapped_column("cuisine_name", String(100), nullable=False)

    user: Mapped["User"] = relationship(back_populates="favoriteCuisines")
