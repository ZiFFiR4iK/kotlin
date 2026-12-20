"""Интерфейс сервиса книг (аналог BookService.java).

Реализация появится на практике 2 вместе с репозиториями.
"""

from abc import ABC, abstractmethod

from app.models.book import Book


class BookService(ABC):
    @abstractmethod
    def find_all(self) -> list[Book]: ...

    @abstractmethod
    def find_by_id(self, book_id: int) -> Book | None: ...

    @abstractmethod
    def save(self, book: Book) -> Book: ...

    @abstractmethod
    def delete_by_id(self, book_id: int) -> None: ...

    @abstractmethod
    def find_by_title_containing(self, title: str) -> list[Book]: ...

    @abstractmethod
    def find_by_author_id(self, author_id: int) -> list[Book]: ...
