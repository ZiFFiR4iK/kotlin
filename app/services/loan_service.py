"""Сервис выдач книг: выдача уменьшает число доступных копий, возврат увеличивает."""

from datetime import datetime, timedelta

from app.models.loan import Loan, LoanStatus
from app.repositories.book_repository import BookRepository
from app.repositories.loan_repository import LoanRepository
from app.repositories.user_repository import UserRepository
from app.schemas.loan import CreateLoanDTO

LOAN_PERIOD_DAYS = 14


class LoanService:
    def __init__(
        self,
        loan_repository: LoanRepository,
        book_repository: BookRepository,
        user_repository: UserRepository,
    ) -> None:
        self.loan_repository = loan_repository
        self.book_repository = book_repository
        self.user_repository = user_repository

    def find_all(self) -> list[Loan]:
        return self.loan_repository.find_all()

    def find_by_id(self, loan_id: int) -> Loan | None:
        return self.loan_repository.find_by_id(loan_id)

    def find_by_user_id(self, user_id: int) -> list[Loan]:
        return self.loan_repository.find_by_user_id(user_id)

    def find_by_book_id(self, book_id: int) -> list[Loan]:
        return self.loan_repository.find_by_book_id(book_id)

    def find_overdue_loans(self) -> list[Loan]:
        return self.loan_repository.find_overdue_loans(datetime.now())

    def issue_loan(self, data: CreateLoanDTO) -> Loan:
        book = self.book_repository.find_by_id(data.book_id)
        if book is None:
            raise ValueError("Книга не найдена")
        if self.user_repository.find_by_id(data.user_id) is None:
            raise ValueError("Пользователь не найден")
        if book.available_copies <= 0:
            raise ValueError(f"Нет доступных копий книги '{book.title}'")

        now = datetime.now()
        loan = Loan(
            book_id=book.id,
            user_id=data.user_id,
            loan_date=now,
            due_date=data.due_date or now + timedelta(days=LOAN_PERIOD_DAYS),
            status=LoanStatus.ACTIVE,
        )
        book.available_copies -= 1
        return self.loan_repository.save(loan)

    def return_loan(self, loan_id: int) -> Loan:
        loan = self.loan_repository.find_by_id(loan_id)
        if loan is None:
            raise ValueError("Выдача не найдена")
        if loan.status is not LoanStatus.ACTIVE:
            raise ValueError("Книга уже возвращена")

        loan.return_date = datetime.now()
        loan.status = LoanStatus.RETURNED
        loan.book.available_copies += 1
        return self.loan_repository.save(loan)
