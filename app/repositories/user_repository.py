"""Репозиторий пользователей (аналог UserRepository.java)."""

from sqlalchemy import exists, or_, select
from sqlalchemy.orm import Session

from app.models.loan import Loan, LoanStatus
from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, User)

    def find_by_email(self, email: str) -> User | None:
        return self.session.scalars(select(User).where(User.email == email)).one_or_none()

    def find_by_name_containing_ignore_case(self, query: str) -> list[User]:
        pattern = f"%{query}%"
        stmt = select(User).where(
            or_(User.first_name.ilike(pattern), User.last_name.ilike(pattern))
        )
        return list(self.session.scalars(stmt))

    def exists_by_email(self, email: str) -> bool:
        return self.session.scalar(select(exists().where(User.email == email)))

    def find_users_with_active_loans(self) -> list[User]:
        stmt = (
            select(User)
            .join(User.loans)
            .where(Loan.status == LoanStatus.ACTIVE)
            .distinct()
        )
        return list(self.session.scalars(stmt))
