def test_signup_login_me_flow(client, signup_and_login):
    u = signup_and_login("d5user@example.com", "secret123")
    # /auth/me
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {u['token']}"})
    assert me.status_code == 200
    body = me.json()
    assert body["email"] == "d5user@example.com"
    assert body["first_name"] == "Test"
    assert body["last_name"] == "User"
