"""DTO автора."""

from datetime import date

from pydantic import Field

from app.schemas.base import CamelModel


class AuthorDTO(CamelModel):
    id: int
    first_name: str
    last_name: str
    birth_date: date | None
    biography: str | None


class CreateAuthorDTO(CamelModel):
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    birth_date: date | None = None
    biography: str | None = None
