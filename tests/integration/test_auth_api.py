"""Интеграционные тесты аутентификации."""


def test_login_success(client, test_user):
    response = client.post(
        "/api/auth/login",
        json={"email": "test@library.com", "password": "password123"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "test@library.com"
    assert body["accessToken"]
    assert body["tokenType"] == "bearer"


def test_login_wrong_password(client, test_user):
    response = client.post(
        "/api/auth/login",
        json={"email": "test@library.com", "password": "wrong"},
    )

    assert response.status_code == 400


def test_login_unknown_email(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "nobody@library.com", "password": "password123"},
    )

    assert response.status_code == 400


def test_me_returns_current_user(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "test@library.com"
    assert "password" not in response.json()


def test_invalid_token_returns_401(client, test_user):
    response = client.get(
        "/api/books", headers={"Authorization": "Bearer invalid.token.here"}
    )

    assert response.status_code == 401


def test_logout(client, auth_headers):
    response = client.post("/api/auth/logout", headers=auth_headers)

    assert response.status_code == 200
