"""Репозиторий авторов (аналог AuthorRepository.java)."""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.author import Author
from app.models.book import Book
from app.repositories.base import BaseRepository


class AuthorRepository(BaseRepository[Author]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Author)

    def find_by_name_containing_ignore_case(self, query: str) -> list[Author]:
        pattern = f"%{query}%"
        stmt = select(Author).where(
            or_(Author.first_name.ilike(pattern), Author.last_name.ilike(pattern))
        )
        return list(self.session.scalars(stmt))

    def find_by_last_name_containing_ignore_case(self, last_name: str) -> list[Author]:
        stmt = select(Author).where(Author.last_name.ilike(f"%{last_name}%"))
        return list(self.session.scalars(stmt))

    def find_authors_with_books(self) -> list[Author]:
        stmt = select(Author).join(Author.books).distinct()
        return list(self.session.scalars(stmt))

    def count_books_by_author_id(self, author_id: int) -> int:
        stmt = select(func.count(Book.id)).where(Book.author_id == author_id)
        return self.session.scalar(stmt) or 0
