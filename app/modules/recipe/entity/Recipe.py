from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import Base, TimestampMixin
from app.modules.recipe.enums.RecipeDifficulty import RecipeDifficulty
from app.modules.recipe.enums.RecipeSource import RecipeSource

if TYPE_CHECKING:
    from app.modules.recipe.entity.RecipeIngredient import RecipeIngredient
    from app.modules.recipe.entity.RecipeStep import RecipeStep


class Recipe(Base, TimestampMixin):

    __tablename__ = "recipes"

    __table_args__ = (
        CheckConstraint("servings > 0", name="ck_recipes_servings_positive"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    userId: Mapped[int] = mapped_column(
        "user_id",
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)

    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    imageUrl: Mapped[str | None] = mapped_column("image_url", Text, nullable=True)

    cuisine: Mapped[str | None] = mapped_column(String(100), nullable=True)

    difficulty: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=RecipeDifficulty.MEDIUM.value,
    )

    servings: Mapped[int] = mapped_column(Integer, nullable=False, default=2)

    prepMinutes: Mapped[int | None] = mapped_column(
        "prep_minutes", Integer, nullable=True
    )

    cookMinutes: Mapped[int | None] = mapped_column(
        "cook_minutes", Integer, nullable=True
    )

    estimatedCost: Mapped[Decimal | None] = mapped_column(
        "estimated_cost", Numeric(12, 2), nullable=True
    )

    # Nutrition engine điền sau, lúc AI sinh ra thì còn null
    caloriesPerServing: Mapped[Decimal | None] = mapped_column(
        "calories_per_serving", Numeric(10, 2), nullable=True
    )
    proteinG: Mapped[Decimal | None] = mapped_column(
        "protein_g", Numeric(10, 2), nullable=True
    )
    carbsG: Mapped[Decimal | None] = mapped_column(
        "carbs_g", Numeric(10, 2), nullable=True
    )
    fatG: Mapped[Decimal | None] = mapped_column(
        "fat_g", Numeric(10, 2), nullable=True
    )

    source: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=RecipeSource.AI_GENERATED.value,
    )

    isFavorite: Mapped[bool] = mapped_column(
        "is_favorite", Boolean, nullable=False, default=False
    )

    ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        back_populates="recipe",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="RecipeIngredient.id",
    )

    steps: Mapped[list["RecipeStep"]] = relationship(
        back_populates="recipe",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="RecipeStep.stepNumber",
    )

    def __repr__(self) -> str:
        return f"<Recipe id={self.id} title={self.title} userId={self.userId}>"
