"""dev1_audit_indexes_triggers

Revision ID: 802c23713d80
Revises: 6e021b84a0a4
Create Date: 2025-10-08 06:52:13.936317

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '802c23713d80'
down_revision: Union[str, Sequence[str], None] = '6e021b84a0a4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass


def upgrade():
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto";')
    op.execute('CREATE EXTENSION IF NOT EXISTS pg_trgm;')
    op.execute('CREATE OR REPLACE FUNCTION set_updated_at() RETURNS trigger AS $$ BEGIN NEW.updated_at = now(); RETURN NEW; END; $$ LANGUAGE plpgsql;')
    op.execute('DROP TRIGGER IF EXISTS trg_users_updated_at ON public.users;')
    op.execute('CREATE TRIGGER trg_users_updated_at BEFORE UPDATE ON public.users FOR EACH ROW EXECUTE FUNCTION set_updated_at();')
    op.execute('CREATE INDEX IF NOT EXISTS idx_users_email_ci_lookup ON public.users (lower(email));')
    op.execute('CREATE INDEX IF NOT EXISTS idx_users_created_at_desc ON public.users (created_at DESC);')
    op.execute('CREATE INDEX IF NOT EXISTS idx_users_active ON public.users (created_at) WHERE deleted_at IS NULL;')


def downgrade():
    op.execute('DROP INDEX IF EXISTS idx_users_active;')
    op.execute('DROP INDEX IF EXISTS idx_users_created_at_desc;')
    op.execute('DROP INDEX IF EXISTS idx_users_email_ci_lookup;')
    op.execute('DROP TRIGGER IF EXISTS trg_users_updated_at ON public.users;')
    op.execute('DROP FUNCTION IF EXISTS set_updated_at();')
