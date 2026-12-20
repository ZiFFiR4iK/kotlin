"""Сервис категорий."""

from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CreateCategoryDTO


class CategoryService:
    def __init__(self, category_repository: CategoryRepository) -> None:
        self.category_repository = category_repository

    def find_all(self) -> list[Category]:
        return self.category_repository.find_all()

    def find_by_id(self, category_id: int) -> Category | None:
        return self.category_repository.find_by_id(category_id)

    def search_by_name(self, query: str) -> list[Category]:
        return self.category_repository.find_by_name_containing_ignore_case(query)

    def create(self, data: CreateCategoryDTO) -> Category:
        if self.category_repository.exists_by_name(data.name):
            raise ValueError(f"Категория '{data.name}' уже существует")
        return self.category_repository.save(Category(**data.model_dump()))

    def update(self, category_id: int, data: CreateCategoryDTO) -> Category | None:
        category = self.category_repository.find_by_id(category_id)
        if category is None:
            return None
        for field, value in data.model_dump().items():
            setattr(category, field, value)
        return self.category_repository.save(category)

    def delete_by_id(self, category_id: int) -> None:
        self.category_repository.delete_by_id(category_id)
