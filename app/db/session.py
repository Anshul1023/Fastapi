import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

def _build_async_pg_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url and url.startswith("postgresql+asyncpg://"):
        return url
    host = os.getenv("DB_HOST", "db")
    port = os.getenv("DB_PORT", "5432")
    user = os.getenv("DB_USER", "admin")
    password = os.getenv("DB_PASS", "admin123")
    name = os.getenv("DB_NAME", "mydb")
    return f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{name}"

ASYNC_DB_URL = _build_async_pg_url()
engine = create_async_engine(ASYNC_DB_URL, future=True, pool_pre_ping=True)
SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)

async def get_db() -> AsyncSession:
    async with SessionLocal() as session:
        yield session
