"""Репозиторий книг (аналог BookRepository.java)."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.author import Author
from app.models.book import Book
from app.models.loan import Loan, LoanStatus
from app.repositories.base import BaseRepository


class BookRepository(BaseRepository[Book]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Book)

    def find_by_title_containing_ignore_case(self, title: str) -> list[Book]:
        stmt = select(Book).where(Book.title.ilike(f"%{title}%"))
        return list(self.session.scalars(stmt))

    def find_by_isbn(self, isbn: str) -> Book | None:
        return self.session.scalars(select(Book).where(Book.isbn == isbn)).one_or_none()

    def find_by_author_id(self, author_id: int) -> list[Book]:
        return list(self.session.scalars(select(Book).where(Book.author_id == author_id)))

    def find_by_category_id(self, category_id: int) -> list[Book]:
        return list(
            self.session.scalars(select(Book).where(Book.category_id == category_id))
        )

    def find_by_available_copies_greater_than(self, copies: int) -> list[Book]:
        return list(
            self.session.scalars(select(Book).where(Book.available_copies > copies))
        )

    def find_by_title_and_author(self, title: str, author_last_name: str) -> list[Book]:
        stmt = (
            select(Book)
            .join(Book.author)
            .where(Book.title.ilike(f"%{title}%"), Author.last_name == author_last_name)
        )
        return list(self.session.scalars(stmt))

    def find_overdue_books(self) -> list[Book]:
        stmt = (
            select(Book)
            .join(Book.loans)
            .where(
                Loan.due_date < datetime.now(),
                Loan.status.in_([LoanStatus.ACTIVE, LoanStatus.OVERDUE]),
            )
            .distinct()
        )
        return list(self.session.scalars(stmt))
