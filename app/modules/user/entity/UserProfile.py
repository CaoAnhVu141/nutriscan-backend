from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Enum, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database import Base, TimestampMixin
from app.modules.user.enums.ActivityLevel import ActivityLevel
from app.modules.user.enums.DietStyle import DietStyle
from app.modules.user.enums.Gender import Gender
from app.modules.user.enums.SpiceLevel import SpiceLevel
from app.modules.user.enums.WeightGoal import WeightGoal

if TYPE_CHECKING:
    from app.modules.user.entity.User import User


class UserProfile(Base, TimestampMixin):

    __tablename__ = "user_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    userId: Mapped[int] = mapped_column(
        "user_id", ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    #Thể trạng
    gender: Mapped[Gender | None] = mapped_column(Enum(Gender, name="gender"))
    birthDate: Mapped[date | None] = mapped_column("birth_date", Date)
    heightCm: Mapped[float | None] = mapped_column("height_cm", Float)
    weightKg: Mapped[float | None] = mapped_column("weight_kg", Float)
    activityLevel: Mapped[ActivityLevel | None] = mapped_column(
        "activity_level", Enum(ActivityLevel, name="activity_level")
    )

    #Khẩu vị
    spiceLevel: Mapped[SpiceLevel | None] = mapped_column(
        "spice_level", Enum(SpiceLevel, name="spice_level")
    )
    dietStyle: Mapped[DietStyle | None] = mapped_column(
        "diet_style", Enum(DietStyle, name="diet_style")
    )

    #Mục tiêu
    weightGoal: Mapped[WeightGoal | None] = mapped_column(
        "weight_goal", Enum(WeightGoal, name="weight_goal")
    )
    dailyCalorieGoal: Mapped[int | None] = mapped_column("daily_calorie_goal", Integer)
    budgetPerMeal: Mapped[float | None] = mapped_column("budget_per_meal", Float)

    user: Mapped["User"] = relationship(back_populates="profile")
