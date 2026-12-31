"""add image url to recipes

Revision ID: 1a7c9e4b2d11
Revises: 0d9e2b7c4a61
"""
from alembic import op
import sqlalchemy as sa

revision = "1a7c9e4b2d11"
down_revision = "0d9e2b7c4a61"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("recipes", sa.Column("image_url", sa.Text(), nullable=True))

def downgrade() -> None:
    op.drop_column("recipes", "image_url")
