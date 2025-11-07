from alembic import op
import sqlalchemy as sa

revision = 'df63b233ceea'
down_revision = 'ae840d520a40'
branch_labels = None
depends_on = None
from alembic import op

USERS_TABLE = "users"

def upgrade():
    # unique(email) only for active rows (deleted_at IS NULL) â€” if soft delete column exists
    op.execute(f"""
    DO $$
    BEGIN
        IF EXISTS (
            SELECT 1
            FROM information_schema.columns
            WHERE table_name = '{USERS_TABLE}' AND column_name = 'deleted_at'
        ) THEN
            EXECUTE $SQL$
                CREATE UNIQUE INDEX IF NOT EXISTS ux_{USERS_TABLE}_email_active
                ON {USERS_TABLE} (email)
                WHERE deleted_at IS NULL
            $SQL$;
        END IF;
    END$$;
    """)

    # created_at / deleted_at helpful read indexes (skip if column missing)
    op.execute(f"""
    DO $$
    BEGIN
        IF EXISTS (
            SELECT 1 FROM information_schema.columns
            WHERE table_name = '{USERS_TABLE}' AND column_name = 'created_at'
        ) THEN
            EXECUTE 'CREATE INDEX IF NOT EXISTS ix_{USERS_TABLE}_created_at ON {USERS_TABLE} (created_at)';
        END IF;

        IF EXISTS (
            SELECT 1 FROM information_schema.columns
            WHERE table_name = '{USERS_TABLE}' AND column_name = 'deleted_at'
        ) THEN
            EXECUTE 'CREATE INDEX IF NOT EXISTS ix_{USERS_TABLE}_deleted_at ON {USERS_TABLE} (deleted_at)';
        END IF;
    END$$;
    """)

def downgrade():
    op.execute(f"DROP INDEX IF EXISTS ux_{USERS_TABLE}_email_active;")
    op.execute(f"DROP INDEX IF EXISTS ix_{USERS_TABLE}_created_at;")
    op.execute(f"DROP INDEX IF EXISTS ix_{USERS_TABLE}_deleted_at;")


def downgrade():
    op.execute('DROP INDEX IF EXISTS ux_users_email_active;')
    op.execute('DROP INDEX IF EXISTS ix_users_created_at;')
    op.execute('DROP INDEX IF EXISTS ix_users_deleted_at;')
