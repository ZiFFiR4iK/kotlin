"""Репозиторий категорий (аналог CategoryRepository.java)."""

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.base import BaseRepository


class CategoryRepository(BaseRepository[Category]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Category)

    def find_by_name(self, name: str) -> Category | None:
        return self.session.scalars(
            select(Category).where(Category.name == name)
        ).one_or_none()

    def find_by_name_containing_ignore_case(self, name: str) -> list[Category]:
        stmt = select(Category).where(Category.name.ilike(f"%{name}%"))
        return list(self.session.scalars(stmt))

    def exists_by_name(self, name: str) -> bool:
        return self.session.scalar(select(exists().where(Category.name == name)))
