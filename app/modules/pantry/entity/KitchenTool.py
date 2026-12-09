from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.common.database import Base, TimestampMixin


class KitchenTool(Base, TimestampMixin):

    __tablename__ = "kitchen_tools"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    userId: Mapped[int] = mapped_column(
        "user_id",
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    toolType: Mapped[str] = mapped_column(
        "tool_type",
        String(100),
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<KitchenTool id={self.id} "
            f"name={self.name} "
            f"userId={self.userId}>"
        )