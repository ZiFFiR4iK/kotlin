"""Реализация сервиса книг (аналог BookServiceImpl.java)."""

from app.models.book import Book
from app.repositories.author_repository import AuthorRepository
from app.repositories.book_repository import BookRepository
from app.repositories.category_repository import CategoryRepository
from app.schemas.book import CreateBookDTO
from app.services.book_service import BookService


class BookServiceImpl(BookService):
    def __init__(
        self,
        book_repository: BookRepository,
        author_repository: AuthorRepository,
        category_repository: CategoryRepository,
    ) -> None:
        self.book_repository = book_repository
        self.author_repository = author_repository
        self.category_repository = category_repository

    def find_all(self) -> list[Book]:
        return self.book_repository.find_all()

    def find_by_id(self, book_id: int) -> Book | None:
        return self.book_repository.find_by_id(book_id)

    def save(self, book: Book) -> Book:
        return self.book_repository.save(book)

    def delete_by_id(self, book_id: int) -> None:
        self.book_repository.delete_by_id(book_id)

    def find_by_title_containing(self, title: str) -> list[Book]:
        return self.book_repository.find_by_title_containing_ignore_case(title)

    def find_by_author_id(self, author_id: int) -> list[Book]:
        return self.book_repository.find_by_author_id(author_id)

    def find_available_books(self) -> list[Book]:
        return self.book_repository.find_by_available_copies_greater_than(0)

    def find_by_isbn(self, isbn: str) -> Book | None:
        return self.book_repository.find_by_isbn(isbn)

    def find_overdue_books(self) -> list[Book]:
        return self.book_repository.find_overdue_books()

    def create_book(self, data: CreateBookDTO) -> Book:
        """Создание книги с автором и категорией (createBookWithAuthorAndCategory)."""
        author = self.author_repository.find_by_id(data.author_id)
        if author is None:
            raise ValueError("Автор не найден")
        category = self.category_repository.find_by_id(data.category_id)
        if category is None:
            raise ValueError("Категория не найдена")
        if self.book_repository.find_by_isbn(data.isbn) is not None:
            raise ValueError(f"Книга с ISBN '{data.isbn}' уже существует")

        book = Book(**data.model_dump(exclude={"author_id", "category_id"}))
        book.author = author
        book.category = category
        return self.book_repository.save(book)

    def update_book(self, book_id: int, data: CreateBookDTO) -> Book | None:
        book = self.book_repository.find_by_id(book_id)
        if book is None:
            return None
        author = self.author_repository.find_by_id(data.author_id)
        if author is None:
            raise ValueError("Автор не найден")
        category = self.category_repository.find_by_id(data.category_id)
        if category is None:
            raise ValueError("Категория не найдена")

        for field, value in data.model_dump(exclude={"author_id", "category_id"}).items():
            setattr(book, field, value)
        book.author = author
        book.category = category
        return self.book_repository.save(book)
