"""users active feed index"""

from alembic import op

# Revision identifiers, used by Alembic.
revision = "ae840d520a40"
down_revision = '9a51e57f4b27'  # keep whatever VS Code shows for your file
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Composite partial index to speed up:
    #   WHERE deleted_at IS NULL
    #   ORDER BY created_at DESC
    #   LIMIT N
    # INCLUDE (id) makes it covering for this SELECT id ... pattern
    op.execute("""
        CREATE INDEX IF NOT EXISTS ix_users_active_created_at_desc
        ON public.users (created_at DESC)
        WHERE deleted_at IS NULL
        INCLUDE (id);
    """)


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_users_active_created_at_desc;")

