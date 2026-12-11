"""add slug to role

Revision ID: 9f41d7c2a6b0
Revises: c436d6429418
Create Date: 2026-12-11 16:35:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9f41d7c2a6b0"
down_revision: Union[str, Sequence[str], None] = "c77e506adfbf"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("role", sa.Column("slug", sa.String(length=50), nullable=True))
    op.execute(
        sa.text(
            """
            UPDATE role
            SET slug = CASE
                WHEN role.name = 'admin' THEN 'admin'
                ELSE left(
                    COALESCE(
                        NULLIF(
                            trim(both '-' FROM lower(regexp_replace(role.name, '[^a-z0-9]+', '-', 'g'))),
                            ''
                        ),
                        'role'
                    ),
                    39
                ) || '-' || role.id::text
            END
            """
        )
    )
    op.alter_column("role", "slug", nullable=False)
    op.create_unique_constraint("uq_role_slug", "role", ["slug"])


def downgrade() -> None:
    op.drop_constraint("uq_role_slug", "role", type_="unique")
    op.drop_column("role", "slug")
