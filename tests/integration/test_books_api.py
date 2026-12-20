"""Интеграционные тесты /api/books (аналог BookControllerIntegrationTest.java)."""


def book_payload(author, category, **overrides) -> dict:
    payload = {
        "title": "Война и мир",
        "isbn": "978-5-17-123456-7",
        "publicationDate": "1869-01-01",
        "availableCopies": 5,
        "authorId": author.id,
        "categoryId": category.id,
    }
    payload.update(overrides)
    return payload


def test_get_all_books_empty(client, auth_headers):
    response = client.get("/api/books", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == []


def test_get_books_without_token_returns_401(client):
    assert client.get("/api/books").status_code == 401


def test_create_book(client, auth_headers, author, category):
    response = client.post(
        "/api/books", json=book_payload(author, category), headers=auth_headers
    )

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Война и мир"
    assert body["isbn"] == "978-5-17-123456-7"
    assert body["authorName"] == "Лев Толстой"
    assert body["categoryName"] == "Художественная литература"


def test_create_book_invalid_payload_returns_422(client, auth_headers, author, category):
    response = client.post(
        "/api/books",
        json=book_payload(author, category, title="", availableCopies=-1),
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_get_book_by_id(client, auth_headers, author, category):
    created = client.post(
        "/api/books", json=book_payload(author, category), headers=auth_headers
    ).json()

    response = client.get(f"/api/books/{created['id']}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["title"] == "Война и мир"


def test_get_book_not_found(client, auth_headers):
    assert client.get("/api/books/99999", headers=auth_headers).status_code == 404


def test_search_books(client, auth_headers, author, category):
    client.post("/api/books", json=book_payload(author, category), headers=auth_headers)

    response = client.get(
        "/api/books/search", params={"title": "война"}, headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Война и мир"


def test_update_book(client, auth_headers, author, category):
    created = client.post(
        "/api/books", json=book_payload(author, category), headers=auth_headers
    ).json()

    response = client.put(
        f"/api/books/{created['id']}",
        json=book_payload(author, category, title="Война и мир (обновлено)", availableCopies=7),
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Война и мир (обновлено)"
    assert response.json()["availableCopies"] == 7


def test_delete_book(client, auth_headers, author, category):
    created = client.post(
        "/api/books", json=book_payload(author, category), headers=auth_headers
    ).json()

    assert client.delete(f"/api/books/{created['id']}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/books/{created['id']}", headers=auth_headers).status_code == 404
