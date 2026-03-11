# ---- Channel CRUD ----


def test_create_channel(client):
    resp = client.post(
        "/channels",
        json={"name": "Google", "channel_type": "google", "config": {"key": "val"}},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Google"
    assert data["channel_type"] == "google"
    assert data["config"] == {"key": "val"}
    assert data["active"] is True
    assert "id" in data


def test_create_channel_defaults(client):
    resp = client.post(
        "/channels", json={"name": "Minimal", "channel_type": "other"}
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["config"] is None
    assert data["active"] is True


def test_create_duplicate_channel(client):
    client.post("/channels", json={"name": "Dup", "channel_type": "x"})
    resp = client.post("/channels", json={"name": "Dup", "channel_type": "x"})
    assert resp.status_code == 409


def test_list_channels_empty(client):
    resp = client.get("/channels")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_channels(client):
    client.post("/channels", json={"name": "A", "channel_type": "a"})
    client.post("/channels", json={"name": "B", "channel_type": "b"})
    resp = client.get("/channels")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_get_channel(client):
    create = client.post("/channels", json={"name": "G", "channel_type": "google"})
    cid = create.json()["id"]
    resp = client.get(f"/channels/{cid}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "G"


def test_get_channel_not_found(client):
    resp = client.get("/channels/9999")
    assert resp.status_code == 404


def test_patch_channel(client):
    create = client.post("/channels", json={"name": "Old", "channel_type": "x"})
    cid = create.json()["id"]
    resp = client.patch(f"/channels/{cid}", json={"name": "New", "active": False})
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "New"
    assert data["active"] is False
    assert data["channel_type"] == "x"


def test_patch_channel_partial(client):
    create = client.post(
        "/channels",
        json={"name": "Keep", "channel_type": "t", "config": {"a": 1}},
    )
    cid = create.json()["id"]
    resp = client.patch(f"/channels/{cid}", json={"active": False})
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Keep"
    assert data["config"] == {"a": 1}
    assert data["active"] is False


def test_patch_channel_not_found(client):
    resp = client.patch("/channels/9999", json={"name": "X"})
    assert resp.status_code == 404


# ---- Seed ----


def test_seed_channels(client):
    resp = client.post("/channels/seed")
    assert resp.status_code == 200
    names = {ch["name"] for ch in resp.json()}
    assert names == {"Google", "Facebook", "Twitter"}


def test_seed_channels_idempotent(client):
    client.post("/channels/seed")
    resp = client.post("/channels/seed")
    assert resp.status_code == 200
    assert len(resp.json()) == 3


# ---- N:N association ----


def _create_theme(client, name="T"):
    return client.post("/themes", json={"name": name}).json()["id"]


def _create_channel(client, name="C", channel_type="x"):
    return client.post(
        "/channels", json={"name": name, "channel_type": channel_type}
    ).json()["id"]


def test_associate_channel_to_theme(client):
    tid = _create_theme(client)
    cid = _create_channel(client)
    resp = client.post(f"/themes/{tid}/channels/{cid}")
    assert resp.status_code == 204


def test_list_theme_channels(client):
    tid = _create_theme(client)
    c1 = _create_channel(client, "C1", "a")
    c2 = _create_channel(client, "C2", "b")
    client.post(f"/themes/{tid}/channels/{c1}")
    client.post(f"/themes/{tid}/channels/{c2}")
    resp = client.get(f"/themes/{tid}/channels")
    assert resp.status_code == 200
    assert len(resp.json()) == 2
    names = {ch["name"] for ch in resp.json()}
    assert names == {"C1", "C2"}


def test_list_theme_channels_empty(client):
    tid = _create_theme(client)
    resp = client.get(f"/themes/{tid}/channels")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_theme_channels_theme_not_found(client):
    resp = client.get("/themes/9999/channels")
    assert resp.status_code == 404


def test_duplicate_association(client):
    tid = _create_theme(client)
    cid = _create_channel(client)
    client.post(f"/themes/{tid}/channels/{cid}")
    resp = client.post(f"/themes/{tid}/channels/{cid}")
    assert resp.status_code == 409


def test_disassociate_channel_from_theme(client):
    tid = _create_theme(client)
    cid = _create_channel(client)
    client.post(f"/themes/{tid}/channels/{cid}")
    resp = client.delete(f"/themes/{tid}/channels/{cid}")
    assert resp.status_code == 204
    assert client.get(f"/themes/{tid}/channels").json() == []


def test_disassociate_not_associated(client):
    tid = _create_theme(client)
    cid = _create_channel(client)
    resp = client.delete(f"/themes/{tid}/channels/{cid}")
    assert resp.status_code == 404


def test_list_channel_themes(client):
    tid = _create_theme(client, "T1")
    cid = _create_channel(client)
    client.post(f"/themes/{tid}/channels/{cid}")
    resp = client.get(f"/channels/{cid}/themes")
    assert resp.status_code == 200
    assert tid in resp.json()


def test_delete_theme_cascades_association(client):
    tid = _create_theme(client)
    cid = _create_channel(client)
    client.post(f"/themes/{tid}/channels/{cid}")
    client.delete(f"/themes/{tid}")
    resp = client.get(f"/channels/{cid}/themes")
    assert resp.status_code == 200
    assert resp.json() == []
