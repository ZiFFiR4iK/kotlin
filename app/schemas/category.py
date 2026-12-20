"""DTO категории."""

from pydantic import Field

from app.schemas.base import CamelModel


class CategoryDTO(CamelModel):
    id: int
    name: str
    description: str | None


class CreateCategoryDTO(CamelModel):
    name: str = Field(min_length=1)
    description: str | None = None
