"""Unit-тесты BookServiceImpl с моками репозиториев (аналог BookServiceTest.java)."""

from datetime import date
from unittest.mock import Mock

import pytest

from app.models import Author, Book, Category
from app.repositories import AuthorRepository, BookRepository, CategoryRepository
from app.schemas.book import CreateBookDTO
from app.services.impl.book_service_impl import BookServiceImpl


@pytest.fixture()
def book_repository() -> Mock:
    return Mock(spec=BookRepository)


@pytest.fixture()
def author_repository() -> Mock:
    return Mock(spec=AuthorRepository)


@pytest.fixture()
def category_repository() -> Mock:
    return Mock(spec=CategoryRepository)


@pytest.fixture()
def service(book_repository, author_repository, category_repository) -> BookServiceImpl:
    return BookServiceImpl(book_repository, author_repository, category_repository)


@pytest.fixture()
def test_book() -> Book:
    author = Author(id=1, first_name="Лев", last_name="Толстой")
    category = Category(id=1, name="Художественная литература")
    return Book(
        id=1,
        title="Война и мир",
        isbn="978-5-17-123456-7",
        publication_date=date(1869, 1, 1),
        available_copies=5,
        author=author,
        category=category,
    )


def test_find_all_returns_all_books(service, book_repository, test_book):
    book_repository.find_all.return_value = [test_book]

    result = service.find_all()

    assert result == [test_book]
    book_repository.find_all.assert_called_once()


def test_find_by_id_when_exists(service, book_repository, test_book):
    book_repository.find_by_id.return_value = test_book

    assert service.find_by_id(1) is test_book
    book_repository.find_by_id.assert_called_once_with(1)


def test_find_by_id_when_not_exists(service, book_repository):
    book_repository.find_by_id.return_value = None

    assert service.find_by_id(999) is None


def test_save_delegates_to_repository(service, book_repository, test_book):
    book_repository.save.return_value = test_book

    assert service.save(test_book) is test_book
    book_repository.save.assert_called_once_with(test_book)


def test_delete_by_id_calls_repository(service, book_repository):
    service.delete_by_id(1)

    book_repository.delete_by_id.assert_called_once_with(1)


def test_find_by_title_containing(service, book_repository, test_book):
    book_repository.find_by_title_containing_ignore_case.return_value = [test_book]

    result = service.find_by_title_containing("война")

    assert result == [test_book]
    book_repository.find_by_title_containing_ignore_case.assert_called_once_with("война")


def test_find_by_author_id(service, book_repository, test_book):
    book_repository.find_by_author_id.return_value = [test_book]

    assert service.find_by_author_id(1) == [test_book]


def test_create_book_with_relations(service, book_repository, author_repository, category_repository, test_book):
    author_repository.find_by_id.return_value = test_book.author
    category_repository.find_by_id.return_value = test_book.category
    book_repository.find_by_isbn.return_value = None
    book_repository.save.side_effect = lambda book: book
    data = CreateBookDTO(
        title="Война и мир",
        isbn="978-5-17-123456-7",
        publication_date=date(1869, 1, 1),
        available_copies=5,
        author_id=1,
        category_id=1,
    )

    result = service.create_book(data)

    assert result.author is test_book.author
    assert result.category is test_book.category
    book_repository.save.assert_called_once()


def test_create_book_unknown_author_raises(service, author_repository):
    author_repository.find_by_id.return_value = None
    data = CreateBookDTO(
        title="Книга",
        isbn="x",
        publication_date=date(2000, 1, 1),
        available_copies=1,
        author_id=999,
        category_id=1,
    )

    with pytest.raises(ValueError, match="Автор не найден"):
        service.create_book(data)


def test_create_book_duplicate_isbn_raises(service, book_repository, author_repository, category_repository, test_book):
    author_repository.find_by_id.return_value = test_book.author
    category_repository.find_by_id.return_value = test_book.category
    book_repository.find_by_isbn.return_value = test_book
    data = CreateBookDTO(
        title="Дубликат",
        isbn=test_book.isbn,
        publication_date=date(2000, 1, 1),
        available_copies=1,
        author_id=1,
        category_id=1,
    )

    with pytest.raises(ValueError, match="уже существует"):
        service.create_book(data)
