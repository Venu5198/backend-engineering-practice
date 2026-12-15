
def register_test_user(client, email="venu@example.com", password="StrongPass123!"):
    return client.post(
        "/api/v1/auth/register",
        json={
            "name": "Venu",
            "email": email,
            "password": password
        }
    )


def login_test_user(client, email="venu@example.com", password="StrongPass123!"):
    return client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password
        }
    )


# 1. Successful registration
def test_register_user(client):
    response = register_test_user(client)

    assert response.status_code == 201
    assert response.json()["name"] == "Venu"
    assert response.json()["email"] == "venu@example.com"
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


# 2. Duplicate email registration
def test_register_duplicate_user(client):
    register_test_user(client)

    response = register_test_user(client)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


# 3. Invalid registration data
def test_register_invalid_email(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Venu",
            "email": "invalid-email",
            "password": "StrongPass123!"
        }
    )

    assert response.status_code == 422


# 4. Successful login
def test_login_user(client):
    register_test_user(client)

    response = login_test_user(client)

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()
    assert response.json()["token_type"] == "bearer"


# 5. Login with incorrect password
def test_login_invalid_password(client):
    register_test_user(client)

    response = login_test_user(
        client,
        password="WrongPassword123!"
    )

    assert response.status_code == 401


# 6. Login with an unregistered email
def test_login_unregistered_user(client):
    response = login_test_user(client)

    assert response.status_code == 401


# 7. Access protected user profile
def test_get_user_profile(client):
    register_test_user(client)
    login_response = login_test_user(client)

    access_token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "venu@example.com"


# 8. Reject invalid access token
def test_get_profile_invalid_token(client):
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401


# 9. Reject refresh token as an access token
def test_refresh_token_cannot_access_profile(client):
    register_test_user(client)
    login_response = login_test_user(client)

    refresh_token = login_response.json()["refresh_token"]

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {refresh_token}"}
    )

    assert response.status_code == 401


# 10. Normal user cannot access admin dashboard
def test_normal_user_cannot_access_admin_dashboard(client):
    register_test_user(client)
    login_response = login_test_user(client)

    access_token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/admin/dashboard",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 403


# 11. Admin can access admin dashboard
def test_admin_can_access_admin_dashboard(client, mongo_test_db):
    register_test_user(client)

    # Promote the test user directly in the test database.
    mongo_test_db["users"].update_one(
        {"email": "venu@example.com"},
        {"$set": {"role": "admin"}}
    )

    login_response = login_test_user(client)
    access_token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/admin/dashboard",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200
    assert response.json()["admin_email"] == "venu@example.com"


# 12. Successful refresh token rotation
def test_refresh_token_rotation(client):
    register_test_user(client)
    login_response = login_test_user(client)

    old_refresh_token = login_response.json()["refresh_token"]

    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh_token}
    )

    assert response.status_code == 200

    new_tokens = response.json()

    # New refresh token must be different.
    assert new_tokens["refresh_token"] != old_refresh_token

    # Newly issued refresh token must work.
    retry_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": new_tokens["refresh_token"]}
    )

    assert retry_response.status_code == 200

# 13. Old refresh token cannot be reused
def test_old_refresh_token_rejected(client):
    register_test_user(client)
    login_response = login_test_user(client)

    old_refresh_token = login_response.json()["refresh_token"]

    client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh_token}
    )

    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh_token}
    )

    assert response.status_code == 401


# 14. Successful logout
def test_logout_user(client):
    register_test_user(client)
    login_response = login_test_user(client)

    refresh_token = login_response.json()["refresh_token"]

    response = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token}
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Successfully logged out"


# 15. Cannot reuse a revoked refresh token for logout
def test_logout_revoked_token(client):
    register_test_user(client)
    login_response = login_test_user(client)

    refresh_token = login_response.json()["refresh_token"]

    client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token}
    )

    response = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token}
    )

    assert response.status_code == 401
