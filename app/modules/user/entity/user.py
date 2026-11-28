from datetime import date

from sqlalchemy import Boolean, Date, Enum, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.common.database import Base, TimestampMixin
from app.modules.user.enums.ActivityLevel import ActivityLevel
from app.modules.user.enums.AuthProvider import AuthProvider
from app.modules.user.enums.Gender import Gender
from app.modules.user.enums.SpiceLevel import SpiceLevel

class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # --- Tài khoản ---
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashedPassword: Mapped[str | None] = mapped_column("hashed_password", String(255))
    fullName: Mapped[str | None] = mapped_column("full_name", String(120))
    avatarUrl: Mapped[str | None] = mapped_column("avatar_url", Text)
    provider: Mapped[AuthProvider] = mapped_column(
        Enum(AuthProvider, name="auth_provider"), default=AuthProvider.LOCAL, nullable=False
    )
    providerUserId: Mapped[str | None] = mapped_column("provider_user_id", String(255))
    isActive: Mapped[bool] = mapped_column("is_active", Boolean, default=True, nullable=False)

    # --- Hồ sơ cá nhân ---
    gender: Mapped[Gender | None] = mapped_column(Enum(Gender, name="gender"))
    birthDate: Mapped[date | None] = mapped_column("birth_date", Date)
    heightCm: Mapped[float | None] = mapped_column("height_cm", Float)
    weightKg: Mapped[float | None] = mapped_column("weight_kg", Float)
    activityLevel: Mapped[ActivityLevel | None] = mapped_column(
        "activity_level", Enum(ActivityLevel, name="activity_level")
    )

    # --- Khẩu vị & mục tiêu ---
    spiceLevel: Mapped[SpiceLevel | None] = mapped_column(
        "spice_level", Enum(SpiceLevel, name="spice_level")
    )
    allergies: Mapped[list[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    dislikedIngredients: Mapped[list[str]] = mapped_column(
        "disliked_ingredients", ARRAY(String), default=list, nullable=False
    )
    favoriteCuisines: Mapped[list[str]] = mapped_column(
        "favorite_cuisines", ARRAY(String), default=list, nullable=False
    )
    dailyCalorieGoal: Mapped[int | None] = mapped_column("daily_calorie_goal", Integer)
    budgetPerMeal: Mapped[float | None] = mapped_column("budget_per_meal", Float)

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email}>"