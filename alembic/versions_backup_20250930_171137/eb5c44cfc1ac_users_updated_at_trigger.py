from typing import Sequence, Union
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "eb5c44cfc1ac"
down_revision: Union[str, Sequence[str], None] = "1bb017072055"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE OR REPLACE FUNCTION set_updated_at()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at := now();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    );
    op.execute(
        """
        DROP TRIGGER IF EXISTS users_set_updated_at ON users;
        CREATE TRIGGER users_set_updated_at
        BEFORE UPDATE ON users
        FOR EACH ROW
        EXECUTE FUNCTION set_updated_at();
        """
    );


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS users_set_updated_at ON users;")
    op.execute("DROP FUNCTION IF EXISTS set_updated_at();")
