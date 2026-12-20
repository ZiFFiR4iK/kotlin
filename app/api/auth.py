"""Контроллер аутентификации (аналог AuthController.java)."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories import UserRepository
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest
from app.schemas.user import UserDTO
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(db))


@router.post("/login", response_model=LoginResponse)
def login(
    data: LoginRequest, service: AuthService = Depends(get_auth_service)
) -> LoginResponse:
    try:
        return service.login(data)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.post("/register", response_model=LoginResponse, status_code=status.HTTP_201_CREATED)
def register(
    data: RegisterRequest, service: AuthService = Depends(get_auth_service)
) -> LoginResponse:
    try:
        return service.register(data)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.post("/logout")
def logout(_: User = Depends(get_current_user)) -> dict[str, str]:
    # JWT не хранится на сервере: клиент удаляет токен у себя.
    return {"message": "Успешный выход из системы"}


@router.get("/me", response_model=UserDTO)
def get_me(current_user: User = Depends(get_current_user)) -> UserDTO:
    return UserDTO.model_validate(current_user)
