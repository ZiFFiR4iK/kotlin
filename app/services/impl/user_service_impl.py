"""Реализация сервиса пользователей (аналог UserServiceImpl.java)."""

from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import CreateUserDTO
from app.services.user_service import UserService


class UserServiceImpl(UserService):
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    def find_all(self) -> list[User]:
        return self.user_repository.find_all()

    def find_by_id(self, user_id: int) -> User | None:
        return self.user_repository.find_by_id(user_id)

    def save(self, user: User) -> User:
        return self.user_repository.save(user)

    def delete_by_id(self, user_id: int) -> None:
        self.user_repository.delete_by_id(user_id)

    def find_by_email(self, email: str) -> User | None:
        return self.user_repository.find_by_email(email)

    def create_user(self, data: CreateUserDTO) -> User:
        if self.user_repository.exists_by_email(data.email):
            raise ValueError(f"Пользователь с email '{data.email}' уже существует")
        user = User(**data.model_dump(exclude={"password"}))
        user.password = hash_password(data.password)
        return self.user_repository.save(user)

    def update_user(self, user_id: int, data: CreateUserDTO) -> User | None:
        user = self.user_repository.find_by_id(user_id)
        if user is None:
            return None
        for field, value in data.model_dump(exclude={"password"}).items():
            setattr(user, field, value)
        user.password = hash_password(data.password)
        return self.user_repository.save(user)
