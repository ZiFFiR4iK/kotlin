"""Загрузка тестовых данных (аналог DataLoader.java).

Запуск: python -m app.core.data_loader
Повторный запуск ничего не дублирует: данные создаются только в пустой БД.
"""

from datetime import date

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import Author, Book, Category, User, UserRole
from app.repositories import (
    AuthorRepository,
    BookRepository,
    CategoryRepository,
    UserRepository,
)


def load_data() -> None:
    with SessionLocal() as session:
        categories = CategoryRepository(session)
        authors = AuthorRepository(session)
        books = BookRepository(session)
        users = UserRepository(session)

        if categories.count() > 0:
            print("Тестовые данные уже загружены — пропуск.")
            return

        fiction = categories.save(
            Category(name="Художественная литература", description="Романы, повести, рассказы")
        )
        science = categories.save(
            Category(name="Научная литература", description="Учебники, научные труды")
        )
        categories.save(Category(name="История", description="Исторические книги"))

        tolstoy = authors.save(
            Author(
                first_name="Лев",
                last_name="Толстой",
                birth_date=date(1828, 9, 9),
                biography="Русский писатель и мыслитель",
            )
        )
        pushkin = authors.save(
            Author(
                first_name="Александр",
                last_name="Пушкин",
                birth_date=date(1799, 6, 6),
                biography="Русский поэт, драматург и прозаик",
            )
        )

        books.save(
            Book(
                title="Война и мир",
                isbn="978-5-17-123456-7",
                publication_date=date(1869, 1, 1),
                available_copies=5,
                author=tolstoy,
                category=fiction,
            )
        )
        books.save(
            Book(
                title="Евгений Онегин",
                isbn="978-5-17-123457-4",
                publication_date=date(1833, 1, 1),
                available_copies=3,
                author=pushkin,
                category=fiction,
            )
        )
        books.save(
            Book(
                title="Капитанская дочка",
                isbn="978-5-17-123459-8",
                publication_date=date(1836, 1, 1),
                available_copies=4,
                author=pushkin,
                category=fiction,
            )
        )

        users.save(
            User(
                email="admin@library.com",
                password=hash_password("admin123"),
                first_name="Администратор",
                last_name="Системы",
                role=UserRole.ADMIN,
            )
        )
        users.save(
            User(
                email="librarian@library.com",
                password=hash_password("librarian123"),
                first_name="Библиотекарь",
                last_name="Главный",
                role=UserRole.LIBRARIAN,
            )
        )
        users.save(
            User(
                email="reader@library.com",
                password=hash_password("reader123"),
                first_name="Читатель",
                last_name="Первый",
                role=UserRole.READER,
            )
        )

        print("Тестовые данные загружены успешно!")


if __name__ == "__main__":
    load_data()
