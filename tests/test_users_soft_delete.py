import os, uuid, time, datetime as dt
from sqlalchemy import create_engine, text

# Match your docker-compose DB (adjust if needed)
DB_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://admin:admin123@db:5432/mydb")
engine = create_engine(DB_URL, future=True)

def test_soft_delete_unique_email_case_insensitive():
    email = "ci_test_py@example.com"
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM public.users WHERE lower(email)=lower(:e)"), {"e": email})

        uid1 = "t_" + uuid.uuid4().hex[:8]
        conn.execute(text("""
            INSERT INTO public.users (id, email, password, first_name, last_name, created_at)
            VALUES (:id, :email, 'dummy-hash', 'Ci', 'Test', NOW())
        """), {"id": uid1, "email": email})

               # duplicate active should fail — use SAVEPOINT + explicit rollback
        raised = False
        sp = conn.begin_nested()  # SAVEPOINT
        try:
            uid2 = "t_" + uuid.uuid4().hex[:8]
            conn.execute(text("""
                INSERT INTO public.users (id, email, password, first_name, last_name, created_at)
                VALUES (:id, :email, 'dummy-hash', 'Ci', 'Test', NOW())
            """), {"id": uid2, "email": email.upper()})
        except Exception:
            raised = True
            sp.rollback()   # <-- IMPORTANT: clear failed state
        else:
            sp.commit()
        assert raised, "Duplicate active email should have failed"
    

        conn.execute(text("""
            UPDATE public.users SET deleted_at = NOW()
            WHERE lower(email)=lower(:e) AND deleted_at IS NULL
        """), {"e": email})

        uid3 = "t_" + uuid.uuid4().hex[:8]
        conn.execute(text("""
            INSERT INTO public.users (id, email, password, first_name, last_name, created_at)
            VALUES (:id, :email, 'dummy-hash', 'Ci', 'Test', NOW())
        """), {"id": uid3, "email": email})

        rows = conn.execute(text("""
            SELECT id, deleted_at FROM public.users
            WHERE lower(email)=lower(:e) ORDER BY created_at
        """), {"e": email}).all()
        assert any(r[0] == uid3 and r[1] is None for r in rows), "Active row after soft delete not found"

def test_updated_at_trigger_moves_forward():
    with engine.begin() as conn:
        row = conn.execute(text("SELECT id, updated_at FROM public.users LIMIT 1")).first()
        assert row, "Need at least one user row"
        uid, before = row
        time.sleep(1.2)
        conn.execute(text("UPDATE public.users SET first_name = first_name WHERE id = :id"), {"id": uid})
        after = conn.execute(text("SELECT updated_at FROM public.users WHERE id = :id"), {"id": uid}).scalar_one()
        assert isinstance(before, dt.datetime) and isinstance(after, dt.datetime)
        assert after > before, "updated_at did not update"
