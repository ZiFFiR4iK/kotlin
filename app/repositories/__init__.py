"""Репозитории для работы с БД (аналог Spring Data JPA)."""

from app.repositories.author_repository import AuthorRepository
from app.repositories.book_repository import BookRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.loan_repository import LoanRepository
from app.repositories.user_repository import UserRepository

__all__ = [
    "AuthorRepository",
    "BookRepository",
    "CategoryRepository",
    "LoanRepository",
    "UserRepository",
]
