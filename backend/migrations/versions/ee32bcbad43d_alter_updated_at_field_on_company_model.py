"""alter updated_at field on company model

Revision ID: ee32bcbad43d
Revises: 0a82b798b550
Create Date: 2026-11-29 16:43:51.613190

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ee32bcbad43d'
down_revision: Union[str, Sequence[str], None] = '0a82b798b550'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        'company',
        'updated_at',
        nullable=False,
        server_default=sa.func.now(),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        'company',
        'updated_at',
        nullable=False,
    )
