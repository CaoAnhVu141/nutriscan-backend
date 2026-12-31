from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import Base, TimestampMixin

if TYPE_CHECKING:
    from app.modules.recipe.entity.Recipe import Recipe


class RecipeFeedback(Base, TimestampMixin):
    __tablename__ = "recipe_feedback"
    __table_args__ = (UniqueConstraint("recipe_id", name="uq_recipe_feedback_recipe_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    userId: Mapped[int] = mapped_column("user_id", ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recipeId: Mapped[int] = mapped_column("recipe_id", ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    rating: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(30), nullable=True)
    note: Mapped[str | None] = mapped_column(String(200), nullable=True)

    recipe: Mapped["Recipe"] = relationship(lazy="selectin")
