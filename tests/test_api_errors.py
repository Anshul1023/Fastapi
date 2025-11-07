import json
import uuid
import urllib.request
import urllib.error

BASE = "http://localhost:8000"


def _call(method: str, path: str, body: dict | None = None):
    """HTTP helper that returns (status_code, body_text) and does not raise on non-2xx."""
    url = BASE + path
    data = None
    headers = {"Content-Type": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.getcode(), resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")


def test_404_not_found_user():
    code, body = _call("GET", "/api/v1/user/email/nope@example.com")
    assert code == 404, f"expected 404, got {code} body={body}"
    j = json.loads(body)
    assert j.get("error") == "not_found"


def test_422_validation_error_on_create():
    code, body = _call("POST", "/api/v1/user", body={"email": "bad@example.com"})
    assert code == 422, f"expected 422, got {code} body={body}"
    j = json.loads(body)
    assert j.get("error") == "validation_error"


def test_409_duplicate_email_on_create():
    # first: create with a unique email
    email = f"dev1_{uuid.uuid4().hex[:8]}@example.com"
    ok, body1 = _call(
        "POST",
        "/api/v1/user",
        body={"email": email, "password": "x", "first_name": "Ci", "last_name": "Test"},
    )
    assert ok in (200, 201), f"expected 200/201 first create, got {ok} body={body1}"

    # second: same email should be 409
    code, body2 = _call(
        "POST",
        "/api/v1/user",
        body={"email": email, "password": "x", "first_name": "Ci", "last_name": "Test"},
    )
    assert code == 409, f"expected 409 on duplicate, got {code} body={body2}"
    j = json.loads(body2)
    # accept your route's current error key too
    assert j.get("error") in ("duplicate", "conflict", "error", "http_error")
