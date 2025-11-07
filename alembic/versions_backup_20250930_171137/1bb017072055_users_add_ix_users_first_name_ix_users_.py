"""users: add ix_users_first_name, ix_users_last_name; drop ix_users_name"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa  # noqa: F401

# revision identifiers, used by Alembic.
revision: str = "1bb017072055"
down_revision: Union[str, Sequence[str], None] = "64bd04f668b4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE INDEX IF NOT EXISTS ix_users_first_name ON users (first_name);")
    op.execute("CREATE INDEX IF NOT EXISTS ix_users_last_name ON users (last_name);")
    op.execute("DROP INDEX IF EXISTS ix_users_name;")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_users_first_name;")
    op.execute("DROP INDEX IF EXISTS ix_users_last_name;")
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1
                FROM information_schema.columns
                WHERE table_name = 'users' AND column_name = 'name'
            ) THEN
                CREATE INDEX IF NOT EXISTS ix_users_name ON users (name);
            END IF;
        END $$;
        """
    )
