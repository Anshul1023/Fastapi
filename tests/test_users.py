import asyncio
import pytest
from app.core.database import AsyncSessionLocal
from app.crud.users import create_user, get_user_by_email

@pytest.mark.asyncio
async def test_create_and_get_user():
    async with AsyncSessionLocal() as db:
        u = await create_user(db, name="Ashfaq", email="ashfaq@example.com", password="x")
        got = await get_user_by_email(db, "ashfaq@example.com")
        assert got and got.id == u.id
