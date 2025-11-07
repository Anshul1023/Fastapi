import os
import uuid
import time
import datetime as dt
from sqlalchemy import create_engine, text

# Adjust if your compose uses a different DSN
DB_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://admin:admin123@db:5432/mydb")
engine = create_engine(DB_URL, future=True)

def _rand() -> str:
    return "t_" + uuid.uuid4().hex[:8]

def test_users_crud_happy_path():
    email = f"{_rand()}@example.com"
    uid = _rand()

    # TX-1: create + initial read (grab updated_at baseline)
    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO public.users (id, email, password, first_name, last_name, created_at)
            VALUES (:id, :email, 'dummy-hash', 'Ci', 'Test', NOW())
        """), {"id": uid, "email": email})

        row = conn.execute(
            text("SELECT id, email, deleted_at, updated_at FROM public.users WHERE id=:id"),
            {"id": uid},
        ).first()
        assert row and row.id == uid and row.deleted_at is None
        before_upd = row.updated_at

    # TX-2: do an UPDATE in a fresh transaction so trigger uses a fresh NOW()
    with engine.begin() as conn:
        new_name = "CiUpdated_" + uuid.uuid4().hex[:4]
        conn.execute(
            text("UPDATE public.users SET first_name=:n WHERE id=:id"),
            {"n": new_name, "id": uid},
        )
        after_upd = conn.execute(
            text("SELECT updated_at FROM public.users WHERE id=:id"),
            {"id": uid},
        ).scalar_one()

        # updated_at must advance
        assert isinstance(before_upd, dt.datetime) and isinstance(after_upd, dt.datetime)
        assert after_upd > before_upd, f"updated_at did not advance: {before_upd} -> {after_upd}"

        # LIST active should include it
        active_ids = [
            r.id
            for r in conn.execute(
                text("""
                    SELECT id
                    FROM public.users
                    WHERE deleted_at IS NULL
                    ORDER BY created_at DESC
                    LIMIT 100
                """)
            )
        ]
        assert uid in active_ids

        # SOFT DELETE
        conn.execute(
            text("UPDATE public.users SET deleted_at = NOW() WHERE id=:id AND deleted_at IS NULL"),
            {"id": uid},
        )

        # LIST active should now EXCLUDE it
        active_ids2 = [
            r.id
            for r in conn.execute(
                text("""
                    SELECT id
                    FROM public.users
                    WHERE deleted_at IS NULL
                    ORDER BY created_at DESC
                    LIMIT 100
                """)
            )
        ]
        assert uid not in active_ids2

        # RESTORE and verify back in active list
        conn.execute(
            text("UPDATE public.users SET deleted_at = NULL WHERE id=:id"),
            {"id": uid},
        )
        active_ids3 = [
            r.id
            for r in conn.execute(
                text("""
                    SELECT id
                    FROM public.users
                    WHERE deleted_at IS NULL
                    ORDER BY created_at DESC
                    LIMIT 100
                """)
            )
        ]
        assert uid in active_ids3
