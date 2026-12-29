"""Интеграционные тесты выдачи и возврата книг через API."""

from datetime import datetime, timedelta

import pytest

from app.models import Book
from app.repositories import BookRepository


@pytest.fixture()
def book(db_session, author, category) -> Book:
    return BookRepository(db_session).save(
        Book(
            title="Война и мир",
            isbn="978-5-17-123456-7",
            available_copies=1,
            author=author,
            category=category,
        )
    )


def test_issue_and_return_loan(client, auth_headers, book, test_user):
    response = client.post(
        "/api/loans",
        json={"bookId": book.id, "userId": test_user.id},
        headers=auth_headers,
    )
    assert response.status_code == 201
    loan = response.json()
    assert loan["status"] == "ACTIVE"

    assert client.get(f"/api/books/{book.id}", headers=auth_headers).json()["availableCopies"] == 0

    # Повторная выдача той же книги невозможна — копий нет
    response = client.post(
        "/api/loans",
        json={"bookId": book.id, "userId": test_user.id},
        headers=auth_headers,
    )
    assert response.status_code == 400

    response = client.post(f"/api/loans/{loan['id']}/return", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "RETURNED"
    assert client.get(f"/api/books/{book.id}", headers=auth_headers).json()["availableCopies"] == 1

    response = client.post(f"/api/loans/{loan['id']}/return", headers=auth_headers)
    assert response.status_code == 400


def test_user_loans(client, auth_headers, book, test_user):
    client.post(
        "/api/loans",
        json={"bookId": book.id, "userId": test_user.id},
        headers=auth_headers,
    )

    response = client.get(f"/api/loans/user/{test_user.id}", headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_overdue_loans_empty(client, auth_headers):
    response = client.get("/api/loans/overdue", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == []


def test_overdue_status_transition_and_return(client, auth_headers, book, test_user):
    past_due = (datetime.now() - timedelta(days=3)).isoformat()
    response = client.post(
        "/api/loans",
        json={"bookId": book.id, "userId": test_user.id, "dueDate": past_due},
        headers=auth_headers,
    )
    assert response.status_code == 201
    loan_id = response.json()["id"]

    # При обращении к выдаче ACTIVE с истёкшим сроком переходит в OVERDUE
    response = client.get(f"/api/loans/{loan_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "OVERDUE"

    response = client.get("/api/loans/overdue", headers=auth_headers)
    assert response.status_code == 200
    assert [loan["id"] for loan in response.json()] == [loan_id]

    assert client.get(f"/api/books/{book.id}", headers=auth_headers).json()["hasOverdue"] is True

    # Просроченную книгу можно вернуть
    response = client.post(f"/api/loans/{loan_id}/return", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "RETURNED"
    assert client.get(f"/api/books/{book.id}", headers=auth_headers).json()["availableCopies"] == 1
