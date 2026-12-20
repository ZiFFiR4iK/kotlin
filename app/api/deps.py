"""Внедрение зависимостей (аналог @Autowired в Spring)."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User, UserRole
from app.repositories import (
    AuthorRepository,
    BookRepository,
    CategoryRepository,
    LoanRepository,
    UserRepository,
)
from app.services.author_service import AuthorService
from app.services.category_service import CategoryService
from app.services.impl.book_service_impl import BookServiceImpl
from app.services.impl.user_service_impl import UserServiceImpl
from app.services.loan_service import LoanService


def get_book_service(db: Session = Depends(get_db)) -> BookServiceImpl:
    return BookServiceImpl(
        BookRepository(db), AuthorRepository(db), CategoryRepository(db)
    )


def get_user_service(db: Session = Depends(get_db)) -> UserServiceImpl:
    return UserServiceImpl(UserRepository(db))


def get_author_service(db: Session = Depends(get_db)) -> AuthorService:
    return AuthorService(AuthorRepository(db))


def get_category_service(db: Session = Depends(get_db)) -> CategoryService:
    return CategoryService(CategoryRepository(db))


def get_loan_service(db: Session = Depends(get_db)) -> LoanService:
    return LoanService(LoanRepository(db), BookRepository(db), UserRepository(db))


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Достаёт пользователя из JWT-токена; 401, если токена нет или он невалиден."""
    unauthorized = HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "Требуется аутентификация",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    email = decode_access_token(credentials.credentials)
    if email is None:
        raise unauthorized
    user = UserRepository(db).find_by_email(email)
    if user is None:
        raise unauthorized
    return user


def require_roles(*roles: UserRole):
    """Зависимость-фабрика: пускает только пользователей с указанной ролью."""

    def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, "Недостаточно прав для этой операции"
            )
        return current_user

    return checker
