
from fastapi.testclient import TestClient

from app.main import app
from app.storage.event_storage import events_db


client = TestClient(app)


def setup_function():
    events_db.clear()


def create_test_event():
    return client.post(
        "/api/v1/events",
        json={
            "event_name": "Python Workshop",
            "location": "Hyderabad",
            "organizer": "Tech Community",
            "total_seats": 100,
        },
    )


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_event():
    response = create_test_event()

    assert response.status_code == 201
    assert response.json()["event_id"]
    assert response.json()["event_name"] == "Python Workshop"


def test_invalid_event():
    response = client.post(
        "/api/v1/events",
        json={
            "event_name": "AB",
            "location": "Hyderabad",
            "organizer": "Tech Community",
            "total_seats": -10,
        },
    )

    assert response.status_code == 422


def test_get_all_events():
    create_test_event()

    response = client.get("/api/v1/events")

    assert response.status_code == 200
    assert response.json()["total_events"] == 1


def test_get_event_by_id():
    created = create_test_event()
    event_id = created.json()["event_id"]

    response = client.get(f"/api/v1/events/{event_id}")

    assert response.status_code == 200
    assert response.json()["event_id"] == event_id


def test_get_event_not_found():
    response = client.get("/api/v1/events/nonexistent")

    assert response.status_code == 404


def test_put_update_event():
    created = create_test_event()
    event_id = created.json()["event_id"]

    response = client.put(
        f"/api/v1/events/{event_id}",
        json={
            "event_name": "Advanced Python Workshop",
            "location": "Bangalore",
            "organizer": "Developer Community",
            "total_seats": 150,
        },
    )

    assert response.status_code == 200
    assert response.json()["event_name"] == "Advanced Python Workshop"
    assert response.json()["total_seats"] == 150


def test_update_event():
    created = create_test_event()
    event_id = created.json()["event_id"]

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={"location": "Chennai"},
    )

    assert response.status_code == 200
    assert response.json()["location"] == "Chennai"
    assert response.json()["event_name"] == "Python Workshop"


def test_patch_empty_request():
    created = create_test_event()
    event_id = created.json()["event_id"]

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={},
    )

    assert response.status_code == 400


def test_patch_null_value():
    created = create_test_event()
    event_id = created.json()["event_id"]

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={"location": None},
    )

    assert response.status_code == 400


def test_patch_nonexistent_event():
    response = client.patch(
        "/api/v1/events/nonexistent",
        json={"location": "Chennai"},
    )

    assert response.status_code == 404


def test_delete_event():
    created = create_test_event()
    event_id = created.json()["event_id"]

    response = client.delete(f"/api/v1/events/{event_id}")

    assert response.status_code == 204

    get_response = client.get(f"/api/v1/events/{event_id}")

    assert get_response.status_code == 404


def test_delete_nonexistent_event():
    response = client.delete("/api/v1/events/nonexistent")

    assert response.status_code == 404
