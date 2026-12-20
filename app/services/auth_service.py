"""Сервис аутентификации (аналог CustomUserDetailsService + AuthenticationManager)."""

from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, LoginResponse


class AuthService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    def login(self, data: LoginRequest) -> LoginResponse:
        user = self.user_repository.find_by_email(data.email)
        if user is None or not verify_password(data.password, user.password):
            raise ValueError("Неверный email или пароль")
        return LoginResponse(
            message="Успешный вход в систему",
            access_token=create_access_token(user.email),
            user_id=user.id,
            email=user.email,
        )

    def get_user_by_email(self, email: str) -> User | None:
        return self.user_repository.find_by_email(email)
