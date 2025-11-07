from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "52ae589eb0a0"
down_revision = "802c23713d80"
branch_labels = None
depends_on = None


def upgrade():
    # Ensure required extensions
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto";')
    op.execute('CREATE EXTENSION IF NOT EXISTS pg_trgm;')

    # Create indexes on ALL foreign-key columns (safe if already exist)
    op.execute("""
    DO $$
    DECLARE r record;
    BEGIN
      FOR r IN
        SELECT
          c.conrelid::regclass AS table_name,
          a.attname            AS column_name
        FROM pg_constraint c
        JOIN unnest(c.conkey) WITH ORDINALITY AS cols(attnum, ord) ON TRUE
        JOIN pg_attribute a
          ON a.attrelid = c.conrelid
         AND a.attnum  = cols.attnum
        WHERE c.contype = 'f'
      LOOP
        EXECUTE format(
          'CREATE INDEX IF NOT EXISTS %I ON %s (%I);',
          'idx_'||replace(cast(r.table_name as text), '"','')||'_'||r.column_name,
          r.table_name,
          r.column_name
        );
      END LOOP;
    END $$;
    """)

    # Create soft-delete partial index on every table having deleted_at
    op.execute("""
    DO $$
    DECLARE r record;
    BEGIN
      FOR r IN
        SELECT table_schema, table_name
        FROM information_schema.columns
        WHERE table_schema='public' AND column_name='deleted_at'
      LOOP
        EXECUTE format(
          'CREATE INDEX IF NOT EXISTS idx_%I_active ON %I.%I (created_at) WHERE deleted_at IS NULL;',
          r.table_name, r.table_schema, r.table_name
        );
      END LOOP;
    END $$;
    """)

    # Set UUID default for primary key id where missing (no data change)
    op.execute("""
    DO $$
    DECLARE r record;
    BEGIN
      FOR r IN
        SELECT c.table_name
        FROM information_schema.columns c
        JOIN information_schema.table_constraints t
          ON t.table_schema=c.table_schema AND t.table_name=c.table_name AND t.constraint_type='PRIMARY KEY'
        JOIN information_schema.key_column_usage k
          ON k.table_schema=t.table_schema AND k.table_name=t.table_name AND k.constraint_name=t.constraint_name
        WHERE c.table_schema='public'
          AND c.column_name='id'
          AND c.data_type='uuid'
          AND k.column_name='id'
          AND c.column_default IS NULL
      LOOP
        EXECUTE format('ALTER TABLE %I ALTER COLUMN id SET DEFAULT gen_random_uuid();', r.table_name);
      END LOOP;
    END $$;
    """)


def downgrade():
    # Drop soft-delete indexes
    op.execute("""
    DO $$
    DECLARE r record;
    BEGIN
      FOR r IN
        SELECT table_schema, table_name
        FROM information_schema.columns
        WHERE table_schema='public' AND column_name='deleted_at'
      LOOP
        EXECUTE format('DROP INDEX IF EXISTS idx_%I_active;', r.table_name);
      END LOOP;
    END $$;
    """)

    # Drop FK indexes
    op.execute("""
    DO $$
    DECLARE r record;
    BEGIN
      FOR r IN
        SELECT
          c.conrelid::regclass AS table_name,
          a.attname            AS column_name
        FROM pg_constraint c
        JOIN unnest(c.conkey) WITH ORDINALITY AS cols(attnum, ord) ON TRUE
        JOIN pg_attribute a
          ON a.attrelid = c.conrelid
         AND a.attnum  = cols.attnum
        WHERE c.contype = 'f'
      LOOP
        EXECUTE format('DROP INDEX IF EXISTS %I;',
                       'idx_'||replace(cast(r.table_name as text), '"','')||'_'||r.column_name);
      END LOOP;
    END $$;
    """)

    # Best-effort: drop UUID default if we set it
    op.execute("""
    DO $$
    DECLARE r record;
    BEGIN
      FOR r IN
        SELECT table_name
        FROM information_schema.columns
        WHERE table_schema='public' AND column_name='id' AND data_type='uuid'
          AND (column_default ILIKE '%gen_random_uuid%')
      LOOP
        EXECUTE format('ALTER TABLE %I ALTER COLUMN id DROP DEFAULT;', r.table_name);
      END LOOP;
    END $$;
    """)
