"""DTO выдачи книги."""

from datetime import datetime

from app.models.loan import Loan, LoanStatus
from app.schemas.base import CamelModel


class LoanDTO(CamelModel):
    id: int
    book_id: int
    book_title: str
    user_id: int
    user_name: str
    user_email: str
    loan_date: datetime
    due_date: datetime
    return_date: datetime | None
    status: LoanStatus

    @classmethod
    def from_entity(cls, loan: Loan) -> "LoanDTO":
        return cls(
            id=loan.id,
            book_id=loan.book_id,
            book_title=loan.book.title,
            user_id=loan.user_id,
            user_name=f"{loan.user.first_name} {loan.user.last_name}",
            user_email=loan.user.email,
            loan_date=loan.loan_date,
            due_date=loan.due_date,
            return_date=loan.return_date,
            status=loan.status,
        )


class CreateLoanDTO(CamelModel):
    book_id: int
    user_id: int
    due_date: datetime | None = None
