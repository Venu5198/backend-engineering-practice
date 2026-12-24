from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_root_metadata() -> None:
    res = client.get("/")
    assert res.status_code == 200
    body = res.json()
    assert body["service"] == "fastapi-docker-lab"
    assert body["storage_mode"] in ("memory", "postgres")


def test_items_crud_memory() -> None:
    created = client.post("/items", json={"title": "Verify pytest"}).json()
    item_id = created["item"]["id"]
    listed = client.get("/items").json()
    assert any(i["id"] == item_id for i in listed["items"])
    deleted = client.delete(f"/items/{item_id}")
    assert deleted.status_code == 200


def test_compute() -> None:
    res = client.get("/compute?n=1000")
    assert res.status_code == 200
    assert "checksum" in res.json()


def test_simulated_dependency_readiness() -> None:
    client.post("/simulate/dependency?healthy=false")
    bad = client.get("/health/ready")
    assert bad.status_code == 503
    client.post("/simulate/dependency?healthy=true")
    good = client.get("/health/ready")
    assert good.status_code == 200
