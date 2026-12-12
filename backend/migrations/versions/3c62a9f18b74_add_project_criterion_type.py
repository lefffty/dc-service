"""store criterion type per project

Revision ID: 3c62a9f18b74
Revises: 9f41d7c2a6b0
Create Date: 2026-12-11 22:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "3c62a9f18b74"
down_revision: Union[str, Sequence[str], None] = "9f41d7c2a6b0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "project_criterion_evaluation",
        sa.Column(
            "criterion_type",
            postgresql.ENUM(name="criteriontype", create_type=False),
            nullable=True,
            comment="Тип критерия, заданный для проекта",
        ),
    )


def downgrade() -> None:
    op.drop_column("project_criterion_evaluation", "criterion_type")
