def test_posts_crud(client, signup_and_login):
    u = signup_and_login("d5poster@example.com", "secret123")
    auth = {"Authorization": f"Bearer {u['token']}"}

    # create
    r = client.post("/posts", json={"title":"Hello","content":"World"}, headers=auth)
    assert r.status_code == 201
    post = r.json(); pid = post["id"]

    # list
    r = client.get("/posts?limit=5&offset=0")
    assert r.status_code == 200
    assert any(p["id"] == pid for p in r.json())

    # get
    r = client.get(f"/posts/{pid}")
    assert r.status_code == 200
    assert r.json()["title"] == "Hello"

    # update
    r = client.put(f"/posts/{pid}", json={"title":"Edited"}, headers=auth)
    assert r.status_code == 200
    assert r.json()["title"] == "Edited"

    # delete
    r = client.delete(f"/posts/{pid}", headers=auth)
    assert r.status_code == 204
