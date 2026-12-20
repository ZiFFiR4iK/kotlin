"""Unit-тесты UserServiceImpl (аналог UserServiceTest.java)."""

from unittest.mock import Mock, patch

import pytest

from app.models import User
from app.repositories import UserRepository
from app.schemas.user import CreateUserDTO
from app.services.impl.user_service_impl import UserServiceImpl


@pytest.fixture()
def user_repository() -> Mock:
    return Mock(spec=UserRepository)


@pytest.fixture()
def service(user_repository) -> UserServiceImpl:
    return UserServiceImpl(user_repository)


@pytest.fixture()
def test_user() -> User:
    return User(
        id=1,
        email="test@library.com",
        password="password123",
        first_name="Тест",
        last_name="Пользователь",
    )


def test_create_user_encodes_password(service, user_repository, test_user):
    user_repository.exists_by_email.return_value = False
    user_repository.save.side_effect = lambda user: user
    data = CreateUserDTO(
        email="test@library.com",
        password="password123",
        first_name="Тест",
        last_name="Пользователь",
    )

    with patch(
        "app.services.impl.user_service_impl.hash_password",
        return_value="encodedPassword",
    ) as mock_hash:
        result = service.create_user(data)

    mock_hash.assert_called_once_with("password123")
    assert result.password == "encodedPassword"
    user_repository.save.assert_called_once()


def test_create_user_duplicate_email_raises(service, user_repository):
    user_repository.exists_by_email.return_value = True
    data = CreateUserDTO(
        email="test@library.com",
        password="password123",
        first_name="Тест",
        last_name="Пользователь",
    )

    with pytest.raises(ValueError, match="уже существует"):
        service.create_user(data)
    user_repository.save.assert_not_called()


def test_find_by_email_when_exists(service, user_repository, test_user):
    user_repository.find_by_email.return_value = test_user

    assert service.find_by_email("test@library.com") is test_user


def test_find_by_email_when_not_exists(service, user_repository):
    user_repository.find_by_email.return_value = None

    assert service.find_by_email("nobody@library.com") is None
