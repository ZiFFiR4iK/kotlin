"""REST-контроллер книг (аналог BookController.java)."""

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_book_service, require_roles
from app.models.user import UserRole
from app.schemas.book import BookDTO, CreateBookDTO
from app.services.impl.book_service_impl import BookServiceImpl

router = APIRouter(prefix="/api/books", tags=["books"])
admin_only = Depends(require_roles(UserRole.ADMIN))


@router.get("", response_model=list[BookDTO])
def get_all_books(service: BookServiceImpl = Depends(get_book_service)) -> list[BookDTO]:
    return [BookDTO.from_entity(book) for book in service.find_all()]


@router.get("/search", response_model=list[BookDTO])
def search_books(
    title: str = Query(min_length=1),
    service: BookServiceImpl = Depends(get_book_service),
) -> list[BookDTO]:
    return [BookDTO.from_entity(book) for book in service.find_by_title_containing(title)]


@router.get("/available", response_model=list[BookDTO])
def get_available_books(
    service: BookServiceImpl = Depends(get_book_service),
) -> list[BookDTO]:
    return [BookDTO.from_entity(book) for book in service.find_available_books()]


@router.get("/{book_id}", response_model=BookDTO)
def get_book_by_id(
    book_id: int, service: BookServiceImpl = Depends(get_book_service)
) -> BookDTO:
    book = service.find_by_id(book_id)
    if book is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Книга не найдена")
    return BookDTO.from_entity(book)


@router.post(
    "",
    response_model=BookDTO,
    status_code=status.HTTP_201_CREATED,
    dependencies=[admin_only],
)
def create_book(
    data: CreateBookDTO, service: BookServiceImpl = Depends(get_book_service)
) -> BookDTO:
    try:
        return BookDTO.from_entity(service.create_book(data))
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.put("/{book_id}", response_model=BookDTO, dependencies=[admin_only])
def update_book(
    book_id: int,
    data: CreateBookDTO,
    service: BookServiceImpl = Depends(get_book_service),
) -> BookDTO:
    try:
        book = service.update_book(book_id, data)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    if book is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Книга не найдена")
    return BookDTO.from_entity(book)


@router.delete(
    "/{book_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[admin_only]
)
def delete_book(
    book_id: int, service: BookServiceImpl = Depends(get_book_service)
) -> None:
    if service.find_by_id(book_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Книга не найдена")
    service.delete_by_id(book_id)
