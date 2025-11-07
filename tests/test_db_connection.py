import os
import pytest
from sqlalchemy import text

# Force test env (har haal me)
os.environ.setdefault("ENV", "test")

# Apne project ka engine import path use karo:
from app.db.session import engine  # async engine expected

@pytest.mark.asyncio
async def test_db_can_connect():
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        assert result.scalar_one() == 1
