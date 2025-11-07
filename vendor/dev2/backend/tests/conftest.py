import os, pytest
from starlette.testclient import TestClient
from app.main import app

@pytest.fixture(scope="session")
def client():
    return TestClient(app)

def _try_login(client: TestClient, email: str, password: str):
    # try plain path
    r = client.post("/auth/login", json={"email": email, "password": password})
    if r.status_code == 404:
        # fallback: versioned path
        r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return r

@pytest.fixture
def signup_and_login(client):
    def _mk(email: str, password: str):
        # try both signup paths too
        rs = client.post("/auth/signup", json={
            "email": email, "password": password,
            "first_name": "Test", "last_name": "User"
        })
        if rs.status_code == 404:
            rs = client.post("/api/v1/auth/signup", json={
                "email": email, "password": password,
                "first_name": "Test", "last_name": "User"
            })

        r = _try_login(client, email, password)
        assert r.status_code == 200, f"Login failed: {r.status_code} {r.text}"
        data = r.json()
        assert "access_token" in data, f"Login JSON: {data}"
        token = data["access_token"]
        return {"token": token, "email": email}
    return _mk
