"""DTO пользователя: пароль никогда не отдаётся клиенту."""

from datetime import datetime

from pydantic import EmailStr, Field

from app.schemas.base import CamelModel


class UserDTO(CamelModel):
    id: int
    email: str
    first_name: str
    last_name: str
    created_at: datetime


class CreateUserDTO(CamelModel):
    email: EmailStr
    password: str = Field(min_length=6)
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
