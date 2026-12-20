"""Интерфейс сервиса пользователей (аналог UserService.java).

Реализация появится на практике 2 вместе с репозиториями.
"""

from abc import ABC, abstractmethod

from app.models.user import User


class UserService(ABC):
    @abstractmethod
    def find_all(self) -> list[User]: ...

    @abstractmethod
    def find_by_id(self, user_id: int) -> User | None: ...

    @abstractmethod
    def save(self, user: User) -> User: ...

    @abstractmethod
    def delete_by_id(self, user_id: int) -> None: ...

    @abstractmethod
    def find_by_email(self, email: str) -> User | None: ...
