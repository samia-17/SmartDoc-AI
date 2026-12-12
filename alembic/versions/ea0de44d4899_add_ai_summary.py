"""add ai summary

Revision ID: ea0de44d4899
Revises: db9b12ac7b2a
Create Date: 2026-09-12 18:56:22.614994

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'ea0de44d4899'
down_revision: Union[str, Sequence[str], None] = 'db9b12ac7b2a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'documents',
        sa.Column('ai_summary', sa.Text(), nullable=True)
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('documents', 'ai_summary')