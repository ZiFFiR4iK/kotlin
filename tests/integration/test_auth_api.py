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


def test_register_creates_reader_and_logs_in(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "newreader@library.com",
            "password": "password123",
            "firstName": "Новый",
            "lastName": "Читатель",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["role"] == "READER"
    assert body["accessToken"]

    me = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {body['accessToken']}"}
    )
    assert me.status_code == 200
    assert me.json()["email"] == "newreader@library.com"


def test_register_duplicate_email(client, test_user):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@library.com",
            "password": "password123",
            "firstName": "Дубль",
            "lastName": "Пользователя",
        },
    )

    assert response.status_code == 400


def test_register_short_password(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "short@library.com",
            "password": "123",
            "firstName": "Короткий",
            "lastName": "Пароль",
        },
    )

    assert response.status_code == 422
