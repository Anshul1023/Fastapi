import os
import pytest

# Read-only env for safety
os.environ.setdefault("ENV", "test")

# Try common import paths for the FastAPI app
app = None
try:
    from app.main import app as _app  # typical layout
    app = _app
except Exception:
    try:
        from main import app as _app  # fallback if app/main.py nahi hai
        app = _app
    except Exception as e:
        raise RuntimeError(f"Could not import FastAPI app: {e}")

from fastapi.testclient import TestClient

def test_docs_or_root_available():
    client = TestClient(app)
    # Prefer /docs (FastAPI default); fallback to root if needed
    paths = ["/docs", "/"]
    ok = False
    for p in paths:
        r = client.get(p)
        if r.status_code == 200:
            ok = True
            break
    assert ok, "Neither /docs nor / returned 200"
