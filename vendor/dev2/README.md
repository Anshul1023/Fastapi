# API Project — Day 1 Starter

This is a minimal FastAPI app with Docker infra (Postgres + Redis) prepared.
Follow the Day 1 steps from chat, or quick start:

## Local run (recommended on Day 1)
```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate  # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Visit http://127.0.0.1:8000 and http://127.0.0.1:8000/docs

## Docker infra
```bash
cd ..
docker compose up -d db redis
```
