"""add structured guidance to recipe steps

Revision ID: 8b53e2a4c921
Revises: 65bb4b853f1c
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "8b53e2a4c921"
down_revision: Union[str, Sequence[str], None] = "65bb4b853f1c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("recipe_steps", sa.Column("ingredient_uses", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))
    op.add_column("recipe_steps", sa.Column("completion_cue", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("recipe_steps", "completion_cue")
    op.drop_column("recipe_steps", "ingredient_uses")
