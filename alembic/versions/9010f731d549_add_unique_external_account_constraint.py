"""add unique external account constraint

Revision ID: 9010f731d549
Revises: 65bb4b853f1c
Create Date: 2026-12-15 21:09:40.728936

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9010f731d549'
down_revision: Union[str, Sequence[str], None] = '65bb4b853f1c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_users_provider_external_account_id",
        "users",
        ["provider", "external_account_id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_users_provider_external_account_id",
        "users",
        type_="unique",
    )