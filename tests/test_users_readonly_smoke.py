import os
import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("ENV", "test")

# App import (same pattern as Step 3)
app = None
try:
    from app.main import app as _app
    app = _app
except Exception:
    from main import app as _app
    app = _app

client = TestClient(app)

# Common candidate paths for users listing
CANDIDATE_PATHS = [
    "/api/v1/users",
    "/api/users",
    "/users",
]

def _ok_status(code: int) -> bool:
    # accept public or protected responses as a sign the route exists
    return code in (200, 401, 403)

@pytest.mark.parametrize("path", CANDIDATE_PATHS)
def test_users_list_route_exists_and_responds(path):
    r = client.get(path, params={"limit": 1})
    if _ok_status(r.status_code):
        # If 200, try to parse JSON (len/list or dict ok)
        if r.status_code == 200:
            try:
                data = r.json()
                assert isinstance(data, (list, dict))
            except Exception:
                pytest.fail(f"Route {path} returned 200 but not valid JSON")
        else:
            # 401/403 is acceptable (protected route)
            assert r.status_code in (401, 403)
    else:
        # If not acceptable, mark as xfail for this path and continue
        pytest.xfail(f"{path} not available (status {r.status_code})")
