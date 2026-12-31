from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.common.database import Base, TimestampMixin


class MealPlan(Base, TimestampMixin):
    __tablename__ = "meal_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    userId: Mapped[int] = mapped_column("user_id", ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    startDate: Mapped[date] = mapped_column("start_date", Date, nullable=False)
    days: Mapped[int] = mapped_column(Integer, nullable=False)
    config: Mapped[dict] = mapped_column(JSON, nullable=False)
    slots: Mapped[list[dict]] = mapped_column(JSON, nullable=False)
