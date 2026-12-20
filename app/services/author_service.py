"""Сервис авторов."""

from app.models.author import Author
from app.repositories.author_repository import AuthorRepository
from app.schemas.author import CreateAuthorDTO


class AuthorService:
    def __init__(self, author_repository: AuthorRepository) -> None:
        self.author_repository = author_repository

    def find_all(self) -> list[Author]:
        return self.author_repository.find_all()

    def find_by_id(self, author_id: int) -> Author | None:
        return self.author_repository.find_by_id(author_id)

    def search_by_name(self, query: str) -> list[Author]:
        return self.author_repository.find_by_name_containing_ignore_case(query)

    def create(self, data: CreateAuthorDTO) -> Author:
        return self.author_repository.save(Author(**data.model_dump()))

    def update(self, author_id: int, data: CreateAuthorDTO) -> Author | None:
        author = self.author_repository.find_by_id(author_id)
        if author is None:
            return None
        for field, value in data.model_dump().items():
            setattr(author, field, value)
        return self.author_repository.save(author)

    def delete_by_id(self, author_id: int) -> None:
        self.author_repository.delete_by_id(author_id)
