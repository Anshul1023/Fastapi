#!/usr/bin/env bash
set -e

python - <<'PY'
import os, time, socket
host = os.environ.get("DB_HOST","db")
port = int(os.environ.get("DB_PORT","5432"))
for i in range(60):
    try:
        with socket.create_connection((host, port), timeout=2):
            print("DB port open"); break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit("Postgres not reachable")
PY

# TEMP: migrations already applied manually
# alembic upgrade head

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
