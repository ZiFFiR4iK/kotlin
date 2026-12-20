"""REST-контроллер авторов."""

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_author_service, require_roles
from app.models.user import UserRole
from app.schemas.author import AuthorDTO, CreateAuthorDTO
from app.services.author_service import AuthorService

router = APIRouter(prefix="/api/authors", tags=["authors"])
admin_only = Depends(require_roles(UserRole.ADMIN))


@router.get("", response_model=list[AuthorDTO])
def get_all_authors(service: AuthorService = Depends(get_author_service)) -> list[AuthorDTO]:
    return [AuthorDTO.model_validate(author) for author in service.find_all()]


@router.get("/search", response_model=list[AuthorDTO])
def search_authors(
    query: str = Query(min_length=1),
    service: AuthorService = Depends(get_author_service),
) -> list[AuthorDTO]:
    return [AuthorDTO.model_validate(author) for author in service.search_by_name(query)]


@router.get("/{author_id}", response_model=AuthorDTO)
def get_author_by_id(
    author_id: int, service: AuthorService = Depends(get_author_service)
) -> AuthorDTO:
    author = service.find_by_id(author_id)
    if author is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Автор не найден")
    return AuthorDTO.model_validate(author)


@router.post(
    "",
    response_model=AuthorDTO,
    status_code=status.HTTP_201_CREATED,
    dependencies=[admin_only],
)
def create_author(
    data: CreateAuthorDTO, service: AuthorService = Depends(get_author_service)
) -> AuthorDTO:
    return AuthorDTO.model_validate(service.create(data))


@router.put("/{author_id}", response_model=AuthorDTO, dependencies=[admin_only])
def update_author(
    author_id: int,
    data: CreateAuthorDTO,
    service: AuthorService = Depends(get_author_service),
) -> AuthorDTO:
    author = service.update(author_id, data)
    if author is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Автор не найден")
    return AuthorDTO.model_validate(author)


@router.delete(
    "/{author_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[admin_only]
)
def delete_author(
    author_id: int, service: AuthorService = Depends(get_author_service)
) -> None:
    if service.find_by_id(author_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Автор не найден")
    service.delete_by_id(author_id)
