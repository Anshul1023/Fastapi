import os
import pytest
from sqlalchemy import text

os.environ.setdefault("ENV", "test")

from app.db.session import engine  # same engine used earlier

TABLE = "smoke_items"

@pytest.mark.asyncio
async def test_crud_smoke_temporary_table():
    async with engine.begin() as conn:
        # 1) CREATE
        await conn.execute(text(f"""
            CREATE TABLE IF NOT EXISTS {TABLE} (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                active BOOLEAN NOT NULL DEFAULT TRUE
            )
        """))

        # 2) INSERT
        result = await conn.execute(
            text(f"INSERT INTO {TABLE} (name, active) VALUES (:n, :a) RETURNING id"),
            {"n": "alpha", "a": True}
        )
        new_id = result.scalar_one()
        assert isinstance(new_id, int)

        # 3) SELECT
        row = (await conn.execute(text(f"SELECT name, active FROM {TABLE} WHERE id=:i"), {"i": new_id})).one()
        assert row.name == "alpha" and row.active is True

        # 4) UPDATE
        await conn.execute(text(f"UPDATE {TABLE} SET name=:n, active=:a WHERE id=:i"),
                           {"n": "beta", "a": False, "i": new_id})
        row2 = (await conn.execute(text(f"SELECT name, active FROM {TABLE} WHERE id=:i"), {"i": new_id})).one()
        assert row2.name == "beta" and row2.active is False

        # 5) DELETE
        await conn.execute(text(f"DELETE FROM {TABLE} WHERE id=:i"), {"i": new_id})
        left = (await conn.execute(text(f"SELECT count(*) FROM {TABLE} WHERE id=:i"), {"i": new_id})).scalar_one()
        assert left == 0

        # 6) DROP (cleanup)
        await conn.execute(text(f"DROP TABLE IF EXISTS {TABLE}"))
