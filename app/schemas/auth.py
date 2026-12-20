"""DTO аутентификации (аналог LoginRequest.java)."""

from pydantic import EmailStr, Field

from app.schemas.base import CamelModel


class LoginRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=1)


class LoginResponse(CamelModel):
    message: str
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str
