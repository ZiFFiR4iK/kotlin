"""Unit-тесты бизнес-логики выдачи и возврата книг."""

from datetime import datetime, timedelta
from unittest.mock import Mock

import pytest

from app.models import Book, Loan, LoanStatus, User
from app.repositories import BookRepository, LoanRepository, UserRepository
from app.schemas.loan import CreateLoanDTO
from app.services.loan_service import LoanService


@pytest.fixture()
def loan_repository() -> Mock:
    return Mock(spec=LoanRepository)


@pytest.fixture()
def book_repository() -> Mock:
    return Mock(spec=BookRepository)


@pytest.fixture()
def user_repository() -> Mock:
    return Mock(spec=UserRepository)


@pytest.fixture()
def service(loan_repository, book_repository, user_repository) -> LoanService:
    return LoanService(loan_repository, book_repository, user_repository)


@pytest.fixture()
def book() -> Book:
    return Book(id=1, title="Война и мир", isbn="x", available_copies=2)


@pytest.fixture()
def user() -> User:
    return User(id=1, email="test@library.com", password="hash", first_name="Т", last_name="П")


def test_issue_loan_decrements_copies(service, loan_repository, book_repository, user_repository, book, user):
    book_repository.find_by_id.return_value = book
    user_repository.find_by_id.return_value = user
    loan_repository.save.side_effect = lambda loan: loan

    loan = service.issue_loan(CreateLoanDTO(book_id=1, user_id=1))

    assert book.available_copies == 1
    assert loan.status is LoanStatus.ACTIVE
    assert loan.due_date > datetime.now()
    loan_repository.save.assert_called_once()


def test_issue_loan_no_copies_raises(service, book_repository, user_repository, book, user):
    book.available_copies = 0
    book_repository.find_by_id.return_value = book
    user_repository.find_by_id.return_value = user

    with pytest.raises(ValueError, match="Нет доступных копий"):
        service.issue_loan(CreateLoanDTO(book_id=1, user_id=1))


def test_issue_loan_unknown_book_raises(service, book_repository):
    book_repository.find_by_id.return_value = None

    with pytest.raises(ValueError, match="Книга не найдена"):
        service.issue_loan(CreateLoanDTO(book_id=999, user_id=1))


def test_return_loan_increments_copies(service, loan_repository, book, user):
    loan = Loan(
        id=1,
        book=book,
        user=user,
        loan_date=datetime.now() - timedelta(days=3),
        due_date=datetime.now() + timedelta(days=11),
        status=LoanStatus.ACTIVE,
    )
    loan_repository.find_by_id.return_value = loan
    loan_repository.save.side_effect = lambda value: value

    result = service.return_loan(1)

    assert result.status is LoanStatus.RETURNED
    assert result.return_date is not None
    assert book.available_copies == 3


def test_find_by_id_marks_overdue(service, loan_repository, book, user):
    loan = Loan(
        id=1,
        book=book,
        user=user,
        loan_date=datetime.now() - timedelta(days=20),
        due_date=datetime.now() - timedelta(days=6),
        status=LoanStatus.ACTIVE,
    )
    loan_repository.find_by_id.return_value = loan
    loan_repository.save.side_effect = lambda value: value

    result = service.find_by_id(1)

    assert result.status is LoanStatus.OVERDUE
    loan_repository.save.assert_called_once_with(loan)


def test_find_by_id_keeps_active_when_not_due(service, loan_repository, book, user):
    loan = Loan(
        id=1,
        book=book,
        user=user,
        loan_date=datetime.now(),
        due_date=datetime.now() + timedelta(days=14),
        status=LoanStatus.ACTIVE,
    )
    loan_repository.find_by_id.return_value = loan

    result = service.find_by_id(1)

    assert result.status is LoanStatus.ACTIVE
    loan_repository.save.assert_not_called()


def test_return_overdue_loan(service, loan_repository, book, user):
    loan = Loan(
        id=1,
        book=book,
        user=user,
        loan_date=datetime.now() - timedelta(days=20),
        due_date=datetime.now() - timedelta(days=6),
        status=LoanStatus.OVERDUE,
    )
    loan_repository.find_by_id.return_value = loan
    loan_repository.save.side_effect = lambda value: value

    result = service.return_loan(1)

    assert result.status is LoanStatus.RETURNED
    assert result.return_date is not None
    assert book.available_copies == 3


def test_return_loan_twice_raises(service, loan_repository, book, user):
    loan = Loan(
        id=1,
        book=book,
        user=user,
        loan_date=datetime.now(),
        due_date=datetime.now(),
        status=LoanStatus.RETURNED,
    )
    loan_repository.find_by_id.return_value = loan

    with pytest.raises(ValueError, match="уже возвращена"):
        service.return_loan(1)
