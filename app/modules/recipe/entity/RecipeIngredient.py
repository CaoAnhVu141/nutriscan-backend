from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import Base

if TYPE_CHECKING:
    from app.modules.recipe.entity.Recipe import Recipe


class RecipeIngredient(Base):

    __tablename__ = "recipe_ingredients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    recipeId: Mapped[int] = mapped_column(
        "recipe_id",
        ForeignKey("recipes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    quantity: Mapped[Decimal | None] = mapped_column(Numeric(12, 3), nullable=True)

    unit: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Rule Engine đánh dấu: nguyên liệu này user đã có trong tủ chưa
    isAvailable: Mapped[bool] = mapped_column(
        "is_available", Boolean, nullable=False, default=False
    )

    note: Mapped[str | None] = mapped_column(String(255), nullable=True)

    recipe: Mapped["Recipe"] = relationship(back_populates="ingredients")

    def __repr__(self) -> str:
        return f"<RecipeIngredient id={self.id} name={self.name}>"
