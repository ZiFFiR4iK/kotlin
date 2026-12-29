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
    author_id: int
    author_name: str
    category_id: int
    category_name: str
    active_loans: int
    has_overdue: bool

    @classmethod
    def from_entity(cls, book: Book) -> "BookDTO":
        active = [
            loan
            for loan in book.loans
            if loan.status in (LoanStatus.ACTIVE, LoanStatus.OVERDUE)
        ]
        now = datetime.now()
        return cls(
            id=book.id,
            title=book.title,
            isbn=book.isbn,
            publication_date=book.publication_date,
            available_copies=book.available_copies,
            author_id=book.author.id,
            author_name=f"{book.author.first_name} {book.author.last_name}",
            category_id=book.category.id,
            category_name=book.category.name,
            active_loans=len(active),
            has_overdue=any(
                loan.status is LoanStatus.OVERDUE or loan.due_date < now
                for loan in active
            ),
        )


class CreateBookDTO(CamelModel):
    title: str = Field(min_length=1, description="Название книги обязательно")
    isbn: str = Field(min_length=1, description="ISBN обязателен")
    publication_date: date
    available_copies: int = Field(gt=0)
    author_id: int
    category_id: int
