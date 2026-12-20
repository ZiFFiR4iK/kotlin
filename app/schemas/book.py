"""DTO книги (аналог BookDTO.java и CreateBookDTO.java)."""

from datetime import date, datetime

from pydantic import Field

from app.models.book import Book
from app.models.loan import LoanStatus
from app.schemas.base import CamelModel


class BookDTO(CamelModel):
    id: int
    title: str
    isbn: str
    publication_date: date | None
    available_copies: int
    author_id: int | None
    author_name: str | None
    category_id: int | None
    category_name: str | None
    active_loans: int
    has_overdue: bool

    @classmethod
    def from_entity(cls, book: Book) -> "BookDTO":
        active = [loan for loan in book.loans if loan.status is LoanStatus.ACTIVE]
        now = datetime.now()
        return cls(
            id=book.id,
            title=book.title,
            isbn=book.isbn,
            publication_date=book.publication_date,
            available_copies=book.available_copies,
            author_id=book.author.id if book.author else None,
            author_name=(
                f"{book.author.first_name} {book.author.last_name}"
                if book.author
                else None
            ),
            category_id=book.category.id if book.category else None,
            category_name=book.category.name if book.category else None,
            active_loans=len(active),
            has_overdue=any(loan.due_date < now for loan in active),
        )


class CreateBookDTO(CamelModel):
    title: str = Field(min_length=1, description="Название книги обязательно")
    isbn: str = Field(min_length=1, description="ISBN обязателен")
    publication_date: date
    available_copies: int = Field(gt=0)
    author_id: int
    category_id: int
