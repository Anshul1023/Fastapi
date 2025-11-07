# fastapi-project

Minimal FastAPI + SQLAlchemy (async) skeleton for Backend Developer 1.

## Quickstart

```bash
# 1) Open terminal in this folder and create a venv
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

# 2) Install requirements
pip install -r requirements.txt

# 3) (Optional) Start PostgreSQL via Docker
docker run --name my-postgres -e POSTGRES_USER=admin -e POSTGRES_PASSWORD=admin123 -e POSTGRES_DB=mydb -p 5432:5432 -d postgres:15

# 4) Run the API
uvicorn app.main:app --reload
```

Health check: http://localhost:8000/health

## Configure DB connection

Copy `.env.example` to `.env` and adjust if needed.
# Monitoring-Platform-Website
## Dev-1 snapshot (DB + tests)

Quick run (Dockerized DB + tests):
```bash
docker compose up -d
docker compose exec api alembic upgrade head
docker cp ./tests fastapi_api:/app/
docker compose exec api sh -lc "python -m pytest -q /app/tests"
## Project Layout (PDF-aligned)
fastapi-project/
+- app/
¦  +- core/
¦  +- api/v1/endpoints/
¦  +- models/
¦  +- schemas/
¦  +- crud/
¦  +- services/
+- docker/
+- monitoring/
+- tests/
+- deployment/
