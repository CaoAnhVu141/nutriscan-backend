from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import Base
from app.modules.user.enums.RestrictionType import RestrictionType

if TYPE_CHECKING:
    from app.modules.user.entity.User import User


class UserIngredientRestriction(Base):

    __tablename__ = "user_ingredient_restrictions"
    __table_args__ = (
        UniqueConstraint("user_id", "ingredient_name", name="uq_user_ingredient_restriction"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    userId: Mapped[int] = mapped_column(
        "user_id", ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    ingredientName: Mapped[str] = mapped_column("ingredient_name", String(100), nullable=False)
    restrictionType: Mapped[RestrictionType] = mapped_column(
        "restriction_type",
        Enum(RestrictionType, name="restriction_type"),
        default=RestrictionType.DISLIKED,
        nullable=False,
    )

    user: Mapped["User"] = relationship(back_populates="restrictions")
