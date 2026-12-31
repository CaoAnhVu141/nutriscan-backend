"""Persist one feedback per saved recipe.

Revision ID: 0d9e2b7c4a61
Revises: 7c4e1a9b2f30
"""

from alembic import op
import sqlalchemy as sa

revision = "0d9e2b7c4a61"
down_revision = "7c4e1a9b2f30"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "recipe_feedback",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("recipe_id", sa.Integer(), sa.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("rating", sa.String(length=20), nullable=False),
        sa.Column("reason", sa.String(length=30), nullable=True),
        sa.Column("note", sa.String(length=200), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("recipe_id", name="uq_recipe_feedback_recipe_id"),
    )
    op.create_index("ix_recipe_feedback_user_id", "recipe_feedback", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_recipe_feedback_user_id", table_name="recipe_feedback")
    op.drop_table("recipe_feedback")
