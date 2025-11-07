"""init schema

Revision ID: 1cd73f372cde
Revises: 873b4901ee99
Create Date: 2025-09-23 16:59:39.601139

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '1cd73f372cde'
down_revision: Union[str, Sequence[str], None] = '873b4901ee99'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass
def downgrade() -> None:
    """Downgrade schema."""
    pass
  
