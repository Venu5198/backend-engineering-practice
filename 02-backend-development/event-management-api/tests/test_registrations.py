from concurrent.futures import ThreadPoolExecutor
def create_test_user_and_token(
    client,
    email="venu@example.com",
):
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Venu",
            "email": email,
            "password": "StrongPass123!",
        },
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "StrongPass123!",
        },
    )

    assert login_response.status_code == 200

    return login_response.json()["access_token"]


def create_registration_test_event(client, total_seats=100):
    response = client.post(
        "/api/v1/events",
        json={
            "event_name": "Python Workshop",
            "location": "Hyderabad",
            "organizer": "Tech Community",
            "total_seats": total_seats,
        },
    )

    assert response.status_code == 201

    return response.json()


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


# 1. Successful event registration
def test_register_for_event(client, mongo_test_db):
    token = create_test_user_and_token(client)
    event = create_registration_test_event(client)

    response = client.post(
        "/api/v1/registrations",
        json={"event_id": event["event_id"]},
        headers=auth_headers(token),
    )

    assert response.status_code == 201

    data = response.json()
    assert data["event_id"] == event["event_id"]
    assert data["status"] == "confirmed"

    stored_event = mongo_test_db["events"].find_one(
        {"event_id": event["event_id"]}
    )
    assert stored_event["registered_count"] == 1


# 2. Prevent duplicate registration
def test_duplicate_registration(client, mongo_test_db):
    token = create_test_user_and_token(client)
    event = create_registration_test_event(client)

    payload = {"event_id": event["event_id"]}
    headers = auth_headers(token)

    first = client.post(
        "/api/v1/registrations",
        json=payload,
        headers=headers,
    )

    second = client.post(
        "/api/v1/registrations",
        json=payload,
        headers=headers,
    )

    assert first.status_code == 201
    assert second.status_code == 409

    stored_event = mongo_test_db["events"].find_one(
        {"event_id": event["event_id"]}
    )
    assert stored_event["registered_count"] == 1


# 3. Event does not exist
def test_register_for_nonexistent_event(client):
    token = create_test_user_and_token(client)

    response = client.post(
        "/api/v1/registrations",
        json={"event_id": "nonexistent-event"},
        headers=auth_headers(token),
    )

    assert response.status_code == 404


# 4. Reject registration when event is full
def test_registration_when_event_is_full(client, mongo_test_db):
    token1 = create_test_user_and_token(
        client,
        "venu@example.com",
    )
    token2 = create_test_user_and_token(
        client,
        "user2@example.com",
    )

    event = create_registration_test_event(client, total_seats=1)

    first = client.post(
        "/api/v1/registrations",
        json={"event_id": event["event_id"]},
        headers=auth_headers(token1),
    )

    second = client.post(
        "/api/v1/registrations",
        json={"event_id": event["event_id"]},
        headers=auth_headers(token2),
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Event is full"

    stored_event = mongo_test_db["events"].find_one(
        {"event_id": event["event_id"]}
    )
    assert stored_event["registered_count"] == 1


# 5. List current user's registrations
def test_list_my_registrations(client):
    token = create_test_user_and_token(client)
    event = create_registration_test_event(client)

    client.post(
        "/api/v1/registrations",
        json={"event_id": event["event_id"]},
        headers=auth_headers(token),
    )

    response = client.get(
        "/api/v1/registrations/me",
        headers=auth_headers(token),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_id"] == event["event_id"]


# 6. Successfully cancel registration
def test_cancel_registration(client, mongo_test_db):
    token = create_test_user_and_token(client)
    event = create_registration_test_event(client)

    client.post(
        "/api/v1/registrations",
        json={"event_id": event["event_id"]},
        headers=auth_headers(token),
    )

    response = client.delete(
        f"/api/v1/registrations/{event['event_id']}",
        headers=auth_headers(token),
    )

    assert response.status_code == 204

    registration = mongo_test_db["registrations"].find_one(
        {
            "event_id": event["event_id"],
        }
    )

    assert registration["status"] == "cancelled"

    stored_event = mongo_test_db["events"].find_one(
        {"event_id": event["event_id"]}
    )
    assert stored_event["registered_count"] == 0


# 7. Cannot cancel an already cancelled registration
def test_cancel_already_cancelled_registration(client):
    token = create_test_user_and_token(client)
    event = create_registration_test_event(client)

    client.post(
        "/api/v1/registrations",
        json={"event_id": event["event_id"]},
        headers=auth_headers(token),
    )

    first = client.delete(
        f"/api/v1/registrations/{event['event_id']}",
        headers=auth_headers(token),
    )

    second = client.delete(
        f"/api/v1/registrations/{event['event_id']}",
        headers=auth_headers(token),
    )

    assert first.status_code == 204
    assert second.status_code == 404


# 8. Cancelled seat becomes available to another user
def test_cancelled_seat_becomes_available(client, mongo_test_db):
    token1 = create_test_user_and_token(
        client,
        "venu@example.com",
    )
    token2 = create_test_user_and_token(
        client,
        "user2@example.com",
    )

    event = create_registration_test_event(client, total_seats=1)

    first = client.post(
        "/api/v1/registrations",
        json={"event_id": event["event_id"]},
        headers=auth_headers(token1),
    )

    assert first.status_code == 201

    cancel = client.delete(
        f"/api/v1/registrations/{event['event_id']}",
        headers=auth_headers(token1),
    )

    assert cancel.status_code == 204

    second = client.post(
        "/api/v1/registrations",
        json={"event_id": event["event_id"]},
        headers=auth_headers(token2),
    )

    assert second.status_code == 201

    stored_event = mongo_test_db["events"].find_one(
        {"event_id": event["event_id"]}
    )
    assert stored_event["registered_count"] == 1

def test_concurrent_registrations_do_not_exceed_capacity(
    client,
    mongo_test_db,
):
    event = create_registration_test_event(client, total_seats=3)
    event_id = event["event_id"]

    # Create 10 different authenticated users.
    tokens = [
        create_test_user_and_token(
            client,
            email=f"user{i}@example.com",
        )
        for i in range(10)
    ]

    def register_user(token):
        return client.post(
            "/api/v1/registrations",
            json={"event_id": event_id},
            headers=auth_headers(token),
        )

    # Submit all 10 registration requests concurrently.
    with ThreadPoolExecutor(max_workers=10) as executor:
        responses = list(executor.map(register_user, tokens))

    successful = [
        response for response in responses
        if response.status_code == 201
    ]

    rejected = [
        response for response in responses
        if response.status_code == 409
    ]

    assert len(successful) == 3
    assert len(rejected) == 7

    stored_event = mongo_test_db["events"].find_one(
        {"event_id": event_id}
    )

    assert stored_event["registered_count"] == 3
    assert stored_event["registered_count"] <= stored_event["total_seats"]

    registrations = list(
        mongo_test_db["registrations"].find(
            {"event_id": event_id, "status": "confirmed"}
        )
    )

    assert len(registrations) == 3