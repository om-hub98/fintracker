import pytest


def test_auth_registration_and_login_flow(client):
    # 1. Register a new user
    register_payload = {
        "email": "alice@example.com",
        "password": "strongpassword123",
        "display_name": "Alice Smith",
        "base_currency": "INR",
        "timezone": "Asia/Kolkata",
    }
    reg_res = client.post("/api/v1/auth/register", json=register_payload)
    assert reg_res.status_code == 201
    user_data = reg_res.json()
    assert user_data["email"] == "alice@example.com"
    assert user_data["display_name"] == "Alice Smith"
    assert "password_hash" not in user_data

    # 2. Duplicate registration fails with 409 CONFLICT
    dup_res = client.post("/api/v1/auth/register", json=register_payload)
    assert dup_res.status_code == 409
    assert dup_res.json()["error"]["code"] == "CONFLICT"

    # 3. Login with invalid password fails
    fail_res = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "wrongpassword"},
    )
    assert fail_res.status_code == 401
    assert fail_res.json()["error"]["code"] == "UNAUTHENTICATED"

    # 4. Successful login returns tokens
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "strongpassword123"},
    )
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert "refresh_token" in token_data
    access_token = token_data["access_token"]
    refresh_token = token_data["refresh_token"]

    # 5. Get current user profile with Bearer token
    me_res = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_res.status_code == 200
    me_data = me_res.json()
    assert me_data["email"] == "alice@example.com"
    assert me_data["base_currency"] == "INR"

    # 6. Refresh token
    refresh_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_res.status_code == 200
    new_tokens = refresh_res.json()
    assert "access_token" in new_tokens
