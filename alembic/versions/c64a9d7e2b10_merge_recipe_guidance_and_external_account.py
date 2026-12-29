"""Merge recipe step guidance and external account constraint branches.

Revision ID: c64a9d7e2b10
Revises: 8b53e2a4c921, 9010f731d549
"""

from typing import Sequence, Union


revision: str = "c64a9d7e2b10"
down_revision: Union[str, Sequence[str], None] = (
    "8b53e2a4c921",
    "9010f731d549",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
