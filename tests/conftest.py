"""Общие фикстуры: тестовая БД с откатом после каждого теста и клиент API.

Аналог @SpringBootTest + @Transactional: каждый тест работает в своей
транзакции, которая откатывается — тесты не оставляют данных и не мешают друг другу.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

import app.models  # noqa: F401 — регистрирует все сущности в Base.metadata
from app.core.config import settings
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app
from app.models import Author, Category, User, UserRole
from app.repositories import AuthorRepository, CategoryRepository, UserRepository

TEST_DB_NAME = "library_db_test"


@pytest.fixture(scope="session")
def test_engine():
    base_url = settings.database_url.rsplit("/", 1)[0]
    admin_engine = create_engine(f"{base_url}/postgres", isolation_level="AUTOCOMMIT")
    with admin_engine.connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": TEST_DB_NAME}
        )
        if not exists:
            conn.execute(text(f"CREATE DATABASE {TEST_DB_NAME}"))
    admin_engine.dispose()

    engine = create_engine(f"{base_url}/{TEST_DB_NAME}")
    # Тестовая БД одноразовая: пересоздаём схему, чтобы она всегда
    # соответствовала текущим моделям (create_all не меняет старые таблицы).
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture()
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def test_user(db_session) -> User:
    return UserRepository(db_session).save(
        User(
            email="test@library.com",
            password=hash_password("password123"),
            first_name="Тест",
            last_name="Пользователь",
            role=UserRole.ADMIN,
        )
    )


@pytest.fixture()
def librarian_user(db_session) -> User:
    return UserRepository(db_session).save(
        User(
            email="librarian@library.com",
            password=hash_password("password123"),
            first_name="Библиотекарь",
            last_name="Тестовый",
            role=UserRole.LIBRARIAN,
        )
    )


@pytest.fixture()
def reader_user(db_session) -> User:
    return UserRepository(db_session).save(
        User(
            email="reader@library.com",
            password=hash_password("password123"),
            first_name="Читатель",
            last_name="Тестовый",
            role=UserRole.READER,
        )
    )


def login_headers(client, email: str) -> dict[str, str]:
    response = client.post(
        "/api/auth/login", json={"email": email, "password": "password123"}
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['accessToken']}"}


@pytest.fixture()
def auth_headers(client, test_user) -> dict[str, str]:
    response = client.post(
        "/api/auth/login",
        json={"email": "test@library.com", "password": "password123"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['accessToken']}"}


@pytest.fixture()
def author(db_session) -> Author:
    return AuthorRepository(db_session).save(Author(first_name="Лев", last_name="Толстой"))


@pytest.fixture()
def category(db_session) -> Category:
    return CategoryRepository(db_session).save(
        Category(name="Художественная литература", description="Романы")
    )
