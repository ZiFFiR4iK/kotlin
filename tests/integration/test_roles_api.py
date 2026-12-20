"""Интеграционные тесты разграничения прав по ролям."""

import pytest

from app.models import Book
from app.repositories import BookRepository
from conftest import login_headers


@pytest.fixture()
def book(db_session, author, category) -> Book:
    return BookRepository(db_session).save(
        Book(
            title="Война и мир",
            isbn="978-5-17-123456-7",
            available_copies=2,
            author=author,
            category=category,
        )
    )


def test_reader_cannot_create_book(client, reader_user, author, category):
    headers = login_headers(client, "reader@library.com")
    response = client.post(
        "/api/books",
        headers=headers,
        json={
            "title": "Книга",
            "isbn": "x",
            "publicationDate": "2000-01-01",
            "availableCopies": 1,
            "authorId": author.id,
            "categoryId": category.id,
        },
    )
    assert response.status_code == 403


def test_reader_cannot_list_users(client, reader_user):
    headers = login_headers(client, "reader@library.com")
    assert client.get("/api/users", headers=headers).status_code == 403


def test_reader_sees_only_own_loans(client, reader_user, librarian_user, book):
    staff = login_headers(client, "librarian@library.com")
    client.post(
        "/api/loans",
        headers=staff,
        json={"bookId": book.id, "userId": librarian_user.id},
    )
    reader = login_headers(client, "reader@library.com")

    response = client.get("/api/loans/my", headers=reader)
    assert response.status_code == 200
    assert response.json() == []

    response = client.get(f"/api/loans/user/{librarian_user.id}", headers=reader)
    assert response.status_code == 403


def test_librarian_issues_but_cannot_delete_book(client, librarian_user, reader_user, book):
    headers = login_headers(client, "librarian@library.com")

    response = client.post(
        "/api/loans",
        headers=headers,
        json={"bookId": book.id, "userId": reader_user.id},
    )
    assert response.status_code == 201

    assert client.delete(f"/api/books/{book.id}", headers=headers).status_code == 403
    assert client.get("/api/users", headers=headers).status_code == 200


def test_admin_creates_user_with_role(client, auth_headers):
    response = client.post(
        "/api/users",
        headers=auth_headers,
        json={
            "email": "new@library.com",
            "password": "password123",
            "firstName": "Новый",
            "lastName": "Библиотекарь",
            "role": "LIBRARIAN",
        },
    )
    assert response.status_code == 201
    assert response.json()["role"] == "LIBRARIAN"
