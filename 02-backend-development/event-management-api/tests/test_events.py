import pytest
from pymongo import MongoClient
from fastapi.testclient import TestClient

from app.main import app
from app.config import MONGODB_URI, MONGODB_TEST_DATABASE, MONGODB_COLLECTION
from app.database import mongodb
from app.storage import event_storage


def create_test_event(client, total_seats=100):
    response = client.post(
        "/api/v1/events",
        json={
            "event_name": "Python Workshop",
            "location": "Hyderabad",
            "organizer": "Tech Community",
            "total_seats": total_seats,
        },
    )
    return response


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_create_event(client, mongo_test_collection):
    response = create_test_event(client)

    assert response.status_code == 201

    data = response.json()
    assert data["event_name"] == "Python Workshop"
    assert "event_id" in data

    stored_event = mongo_test_collection.find_one(
        {"event_id": data["event_id"]}
    )
    assert stored_event is not None


def test_create_event_invalid_data(client):
    response = client.post(
        "/api/v1/events",
        json={
            "event_name": "A",
            "location": "Hyderabad",
            "organizer": "Tech Community",
            "total_seats": -5
        }
    )
    assert response.status_code == 422


def test_get_all_events(client):
    create_test_event(client)

    response = client.get("/api/v1/events")

    assert response.status_code == 200
    assert response.json()["total_events"] == 1


def test_get_event_by_id(client):
    create_response = create_test_event(client)
    event_id = create_response.json()["event_id"]

    response = client.get(f"/api/v1/events/{event_id}")

    assert response.status_code == 200
    assert response.json()["event_id"] == event_id


def test_get_event_not_found(client):
    response = client.get("/api/v1/events/nonexistent-id")
    assert response.status_code == 404


def test_put_update_event(client):
    create_response = create_test_event(client)
    event_id = create_response.json()["event_id"]

    response = client.put(
        f"/api/v1/events/{event_id}",
        json={
            "event_name": "Advanced Python Workshop",
            "location": "Bangalore",
            "organizer": "Python Community",
            "total_seats": 150
        }
    )

    assert response.status_code == 200
    assert response.json()["event_name"] == "Advanced Python Workshop"


def test_update_event(client):
    create_response = create_test_event(client)
    event_id = create_response.json()["event_id"]

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={"event_name": "Updated Python Workshop"}
    )

    assert response.status_code == 200
    assert response.json()["event_name"] == "Updated Python Workshop"


def test_patch_empty_request(client):
    create_response = create_test_event(client)
    event_id = create_response.json()["event_id"]

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={}
    )

    assert response.status_code == 400


def test_patch_null_value(client):
    create_response = create_test_event(client)
    event_id = create_response.json()["event_id"]

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={"event_name": None}
    )

    assert response.status_code == 400


def test_patch_nonexistent_event(client):
    response = client.patch(
        "/api/v1/events/nonexistent-id",
        json={"event_name": "Updated Event"}
    )

    assert response.status_code == 404


def test_delete_event(client):
    create_response = create_test_event(client)
    event_id = create_response.json()["event_id"]

    response = client.delete(f"/api/v1/events/{event_id}")

    assert response.status_code == 204

    get_response = client.get(f"/api/v1/events/{event_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_event(client):
    response = client.delete("/api/v1/events/nonexistent-id")
    assert response.status_code == 404

def test_cannot_reduce_capacity_below_registered_count(
    client,
    mongo_test_collection,
):
    create_response = create_test_event(client, total_seats=5)
    event_id = create_response.json()["event_id"]

    mongo_test_collection.update_one(
        {"event_id": event_id},
        {"$set": {"registered_count": 2}},
    )

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={"total_seats": 1},
    )

    assert response.status_code == 409
    assert "lower than confirmed registrations" in response.json()["detail"]


def test_can_increase_capacity_above_registered_count(
    client,
    mongo_test_collection,
):
    create_response = create_test_event(client, total_seats=5)
    event_id = create_response.json()["event_id"]

    mongo_test_collection.update_one(
        {"event_id": event_id},
        {"$set": {"registered_count": 2}},
    )

    response = client.patch(
        f"/api/v1/events/{event_id}",
        json={"total_seats": 10},
    )

    assert response.status_code == 200
    assert response.json()["total_seats"] == 10
    assert response.json()["registered_count"] == 2