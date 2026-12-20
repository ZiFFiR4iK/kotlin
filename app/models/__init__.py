"""Доменные сущности (аналог пакета entity в Spring Boot)."""

from app.models.author import Author
from app.models.book import Book
from app.models.category import Category
from app.models.loan import Loan, LoanStatus
from app.models.user import User, UserRole

__all__ = ["Author", "Book", "Category", "Loan", "LoanStatus", "User", "UserRole"]
