"""split users.name into first_name and last_name

Revision ID: 64bd04f668b4
Revises: 9a51e57f4b27
Create Date: 2025-09-25
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa  # noqa: F401

# revision identifiers, used by Alembic.
revision: str = "64bd04f668b4"
down_revision: Union[str, Sequence[str], None] = "9a51e57f4b27"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add first_name/last_name, backfill from name, then drop name."""
    # 1) add columns (nullable for backfill)
    op.add_column("users", sa.Column("first_name", sa.String(length=120), nullable=True))
    op.add_column("users", sa.Column("last_name", sa.String(length=120), nullable=True))

    # 2) backfill (split on first space; tail goes to last_name; if no space -> last_name='')
    op.execute(
        """
        UPDATE users
        SET
          first_name = COALESCE(NULLIF(split_part(name, ' ', 1), ''), ''),
          last_name  = COALESCE(
                          NULLIF(regexp_replace(name, '^\S+\s*', ''), ''),
                          ''
                        );
        """
    )

    # 3) enforce NOT NULL
    op.alter_column("users", "first_name", nullable=False)
    op.alter_column("users", "last_name", nullable=False)

    # 4) drop the old column
    op.drop_column("users", "name")


def downgrade() -> None:
    """Recreate name from first_name + last_name and drop new columns."""
    # 1) recreate name (nullable for backfill)
    op.add_column("users", sa.Column("name", sa.String(length=120), nullable=True))

    # 2) backfill
    op.execute(
        """
        UPDATE users
        SET name = trim(both ' ' from concat_ws(' ', first_name, last_name));
        """
    )

    # 3) enforce NOT NULL
    op.alter_column("users", "name", nullable=False)

    # 4) drop new columns
    op.drop_column("users", "first_name")
    op.drop_column("users", "last_name")
