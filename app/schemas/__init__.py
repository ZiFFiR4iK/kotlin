"""DTO-схемы Pydantic для API (аналог пакета dto)."""

from app.schemas.author import AuthorDTO, CreateAuthorDTO
from app.schemas.book import BookDTO, CreateBookDTO
from app.schemas.category import CategoryDTO, CreateCategoryDTO
from app.schemas.loan import CreateLoanDTO, LoanDTO
from app.schemas.user import CreateUserDTO, UserDTO

__all__ = [
    "AuthorDTO",
    "CreateAuthorDTO",
    "BookDTO",
    "CreateBookDTO",
    "CategoryDTO",
    "CreateCategoryDTO",
    "CreateLoanDTO",
    "LoanDTO",
    "CreateUserDTO",
    "UserDTO",
]
