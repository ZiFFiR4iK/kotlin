"""Репозиторий выдач книг (аналог LoanRepository.java)."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.loan import Loan, LoanStatus
from app.repositories.base import BaseRepository


class LoanRepository(BaseRepository[Loan]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Loan)

    def find_by_user_id(self, user_id: int) -> list[Loan]:
        return list(self.session.scalars(select(Loan).where(Loan.user_id == user_id)))

    def find_by_user_id_and_status(self, user_id: int, status: LoanStatus) -> list[Loan]:
        stmt = select(Loan).where(Loan.user_id == user_id, Loan.status == status)
        return list(self.session.scalars(stmt))

    def find_by_book_id(self, book_id: int) -> list[Loan]:
        return list(self.session.scalars(select(Loan).where(Loan.book_id == book_id)))

    def find_overdue_loans(self, current_date: datetime) -> list[Loan]:
        stmt = select(Loan).where(
            Loan.due_date < current_date,
            Loan.status.in_([LoanStatus.ACTIVE, LoanStatus.OVERDUE]),
        )
        return list(self.session.scalars(stmt))

    def find_by_status(self, status: LoanStatus) -> list[Loan]:
        return list(self.session.scalars(select(Loan).where(Loan.status == status)))

    def find_active_loan_by_book_and_user(self, book_id: int, user_id: int) -> Loan | None:
        stmt = select(Loan).where(
            Loan.book_id == book_id,
            Loan.user_id == user_id,
            Loan.status == LoanStatus.ACTIVE,
        )
        return self.session.scalars(stmt).one_or_none()
