from datetime import date
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.common.database import Base, TimestampMixin
from app.modules.nutrition.enums.MealType import MealType


class MealLog(Base, TimestampMixin):

    __tablename__ = "meal_logs"

    __table_args__ = (
        CheckConstraint("servings > 0", name="ck_meal_logs_servings_positive"),
        Index("ix_meal_logs_user_date", "user_id", "log_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    userId: Mapped[int] = mapped_column(
        "user_id",
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    logDate: Mapped[date] = mapped_column("log_date", Date, nullable=False)

    mealType: Mapped[str] = mapped_column(
        "meal_type",
        String(20),
        nullable=False,
        default=MealType.LUNCH.value,
    )

    # Xoá công thức thì nhật ký vẫn còn, chỉ mất đường dẫn sang chi tiết món
    recipeId: Mapped[int | None] = mapped_column(
        "recipe_id",
        ForeignKey("recipes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    displayName: Mapped[str] = mapped_column(
        "display_name", String(255), nullable=False
    )

    servings: Mapped[Decimal] = mapped_column(
        Numeric(6, 2), nullable=False, default=Decimal("1")
    )

    # Snapshot: tổng cho toàn bộ số khẩu phần đã ăn, không phải cho 1 khẩu phần
    caloriesKcal: Mapped[Decimal | None] = mapped_column(
        "calories_kcal", Numeric(10, 2), nullable=True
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

    note: Mapped[str | None] = mapped_column(String(255), nullable=True)

    def __repr__(self) -> str:
        return f"<MealLog id={self.id} {self.logDate} {self.displayName}>"
