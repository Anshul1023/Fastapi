"""users soft delete (deleted_at + partial unique email)

Revision ID: 85075752fb73
Revises: eb5c44cfc1ac
Create Date: 2025-09-26 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "85075752fb73"
down_revision: Union[str, Sequence[str], None] = "eb5c44cfc1ac"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1) add deleted_at column (nullable)
    op.add_column(
        "users",
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
    )

    # 2) drop old unique index on lower(email) if present
    op.execute("DROP INDEX IF EXISTS uq_users_email_ci;")

    # 3) create partial unique index: unique only for active (not deleted) rows
    op.execute(
        """
        CREATE UNIQUE INDEX uq_users_email_ci_active
        ON users ((lower(email)))
        WHERE deleted_at IS NULL;
        """
    )


def downgrade() -> None:
    # revert to old state: drop partial unique index, restore old unique, drop column
    op.execute("DROP INDEX IF EXISTS uq_users_email_ci_active;")
    op.execute(
        "CREATE UNIQUE INDEX uq_users_email_ci ON users ((lower(email)));"
    )
    op.drop_column("users", "deleted_at")
