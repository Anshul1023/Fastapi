"""change id to string

Revision ID: 254ac0b03f3a
Revises: 1cd73f372cde
Create Date: 2025-09-23 17:57:22.774714
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

# --- Alembic identifiers (no type annotations!) ---
revision = '254ac0b03f3a'
down_revision = '1cd73f372cde'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Upgrade schema: change users.id from UUID -> STRING without re-creating table."""
    # If earlier migrations created users with UUID id, this will cast it to text.
    op.alter_column(
        'users',
        'id',
        existing_type=PG_UUID(),
        type_=sa.String(),
        postgresql_using='id::text'
    )
    # NOTE:
    # - Do NOT create the table here (it already exists from earlier revision).
    # - Primary key already implies an index; no need to add ix_users_id here.
    # - Email unique index was created in the first migration.


def downgrade() -> None:
    """Downgrade schema: revert users.id back to UUID."""
    op.alter_column(
        'users',
        'id',
        existing_type=sa.String(),
        type_=PG_UUID(),
        postgresql_using='id::uuid'
    )
