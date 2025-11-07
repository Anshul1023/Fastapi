"""users indexes (lower(email), name, created_at)

Revision ID: 9a51e57f4b27
Revises: 254ac0b03f3a
Create Date: 2025-09-25 06:52:56.117656
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa  # noqa: F401  (kept for consistency with other migrations)

# revision identifiers, used by Alembic.
revision: str = "9a51e57f4b27"
down_revision: Union[str, Sequence[str], None] = "254ac0b03f3a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add helpful indexes for search/sort and case-insensitive email uniqueness."""
    # Case-insensitive unique email (prevents 'A@b.com' and 'a@b.com' duplicates)
    op.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_users_email_ci "
        "ON users (LOWER(email));"
    )

    # Name index for search/filtering
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_users_name "
        "ON users (name);"
    )

    # Recency sort index (most recent first)
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_users_created_at "
        "ON users (created_at DESC);"
    )


def downgrade() -> None:
    """Remove the indexes added in upgrade()."""
    op.execute("DROP INDEX IF EXISTS uq_users_email_ci;")
    op.execute("DROP INDEX IF EXISTS ix_users_name;")
    op.execute("DROP INDEX IF EXISTS ix_users_created_at;")
