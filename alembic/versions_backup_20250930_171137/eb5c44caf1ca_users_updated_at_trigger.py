from alembic import op
import sqlalchemy as sa

revision = 'eb5c44caf1ca'
down_revision = 'df63b233ceea'
branch_labels = None
depends_on = None
def upgrade():
    # create or replace function that updates updated_at on each UPDATE
    from alembic import op
    op.execute("""
    CREATE OR REPLACE FUNCTION public.set_updated_at()
    RETURNS trigger AS $$
    BEGIN
        NEW.updated_at := NOW();
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql;
    """)

    # add trigger if not exists
    op.execute("""
    DO $$
    BEGIN
      IF NOT EXISTS (
        SELECT 1 FROM pg_trigger WHERE tgname = 'trg_set_updated_at_users'
      ) THEN
        CREATE TRIGGER trg_set_updated_at_users
        BEFORE UPDATE ON public.users
        FOR EACH ROW
        EXECUTE FUNCTION public.set_updated_at();
      END IF;
    END$$;
    """)

def downgrade():
    from alembic import op
    op.execute("DROP TRIGGER IF EXISTS trg_set_updated_at_users ON public.users;")
    # function ko rehne do (agar baad me dusri tables use karen). 
    # agar drop karna ho, uncomment:
    # op.execute('DROP FUNCTION IF EXISTS public.set_updated_at();')

