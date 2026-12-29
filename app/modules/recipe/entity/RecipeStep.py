from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    JSON,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import Base

if TYPE_CHECKING:
    from app.modules.recipe.entity.Recipe import Recipe


class RecipeStep(Base):

    __tablename__ = "recipe_steps"

    __table_args__ = (
        UniqueConstraint("recipe_id", "step_number", name="uq_recipe_step_number"),
        CheckConstraint("step_number > 0", name="ck_recipe_steps_number_positive"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    recipeId: Mapped[int] = mapped_column(
        "recipe_id",
        ForeignKey("recipes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    stepNumber: Mapped[int] = mapped_column("step_number", Integer, nullable=False)

    instruction: Mapped[str] = mapped_column(Text, nullable=False)

    durationMinutes: Mapped[int | None] = mapped_column(
        "duration_minutes", Integer, nullable=True
    )

    ingredientUses: Mapped[list[dict]] = mapped_column(
        "ingredient_uses", JSON, nullable=False, default=list
    )

    completionCue: Mapped[str | None] = mapped_column(
        "completion_cue", Text, nullable=True
    )

    recipe: Mapped["Recipe"] = relationship(back_populates="steps")

    def __repr__(self) -> str:
        return f"<RecipeStep id={self.id} recipeId={self.recipeId} step={self.stepNumber}>"
