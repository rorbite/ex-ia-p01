def test_create_theme(client):
    resp = client.post("/themes", json={"name": "Política", "description": "desc"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Política"
    assert data["description"] == "desc"
    assert "id" in data
    assert "created_at" in data


def test_create_theme_without_description(client):
    resp = client.post("/themes", json={"name": "Economia"})
    assert resp.status_code == 201
    assert resp.json()["description"] is None


def test_create_duplicate_theme(client):
    client.post("/themes", json={"name": "Dup"})
    resp = client.post("/themes", json={"name": "Dup"})
    assert resp.status_code == 409


def test_list_themes_empty(client):
    resp = client.get("/themes")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_themes(client):
    client.post("/themes", json={"name": "A"})
    client.post("/themes", json={"name": "B"})
    resp = client.get("/themes")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_get_theme(client):
    create_resp = client.post("/themes", json={"name": "Tech"})
    theme_id = create_resp.json()["id"]
    resp = client.get(f"/themes/{theme_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Tech"


def test_get_theme_not_found(client):
    resp = client.get("/themes/9999")
    assert resp.status_code == 404


def test_delete_theme(client):
    create_resp = client.post("/themes", json={"name": "ToDelete"})
    theme_id = create_resp.json()["id"]
    resp = client.delete(f"/themes/{theme_id}")
    assert resp.status_code == 204
    assert client.get(f"/themes/{theme_id}").status_code == 404


def test_delete_theme_not_found(client):
    resp = client.delete("/themes/9999")
    assert resp.status_code == 404
