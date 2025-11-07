#!/bin/sh
set -e

python - <<'PY'
import time, os, sys
try:
    import psycopg
except Exception:
    sys.exit(0)
url = os.environ.get("DATABASE_URL")
if not url:
    sys.exit(0)
for i in range(30):
    try:
        with psycopg.connect(url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                print("DB ready")
                sys.exit(0)
    except Exception as e:
        print("DB not ready yet...", e)
        time.sleep(1)
sys.exit(0)
PY

alembic upgrade head || true
exec gunicorn -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --workers 2 app.main:app
