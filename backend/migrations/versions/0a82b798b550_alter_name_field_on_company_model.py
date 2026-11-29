"""alter name field on company model

Revision ID: 0a82b798b550
Revises: 
Create Date: 2026-11-29 15:19:27.013247

"""
from typing import Sequence, Union

from app.core.constants import CompanyConsts

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0a82b798b550'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "company",
        "name",
        existing_type=sa.VARCHAR(),
        type_=sa.String(length=CompanyConsts.NAME_LENGTH),
        existing_nullable=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "company",
        "name",
        existing_type=sa.String(length=CompanyConsts.NAME_LENGTH),
        type_=sa.VARCHAR(),
        existing_nullable=False,
    )
