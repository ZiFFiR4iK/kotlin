"""Сущность «Выдача книги» — таблица loans."""

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.book import Book
    from app.models.user import User


class LoanStatus(enum.Enum):
    ACTIVE = "ACTIVE"
    RETURNED = "RETURNED"
    OVERDUE = "OVERDUE"


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    loan_date: Mapped[datetime]
    due_date: Mapped[datetime]
    return_date: Mapped[datetime | None]
    status: Mapped[LoanStatus] = mapped_column(
        Enum(LoanStatus, name="loan_status"),
        default=LoanStatus.ACTIVE,
    )

    book: Mapped["Book"] = relationship(back_populates="loans")
    user: Mapped["User"] = relationship(back_populates="loans")

    def __repr__(self) -> str:
        return f"Loan(id={self.id}, book_id={self.book_id}, status={self.status.value})"
