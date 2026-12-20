"""Точка входа приложения (аналог LibraryManagementApplication.java)."""

from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import auth, authors, books, categories, loans, users
from app.api.deps import get_current_user
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    description="Система управления библиотекой",
    version="0.4.0",
)

# /api/auth/** открыт, остальные /api/** требуют JWT (аналог SecurityConfig).
app.include_router(auth.router)
protected = [Depends(get_current_user)]
app.include_router(books.router, dependencies=protected)
app.include_router(authors.router, dependencies=protected)
app.include_router(categories.router, dependencies=protected)
app.include_router(users.router, dependencies=protected)
app.include_router(loans.router, dependencies=protected)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "application": settings.app_name}


# Веб-интерфейс: / — страница входа, /app.html — рабочее место.
# Монтируется после API-маршрутов, поэтому /api/** и /docs имеют приоритет.
app.mount(
    "/",
    StaticFiles(directory=Path(__file__).parent / "web", html=True),
    name="web",
)
