"""DTO аутентификации (аналог LoginRequest.java)."""

from pydantic import EmailStr, Field

from app.models.user import UserRole
from app.schemas.base import CamelModel


class LoginRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=1)


class RegisterRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=6)
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)


class LoginResponse(CamelModel):
    message: str
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str
    role: UserRole
