"""REST-контроллер категорий."""

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_category_service, require_roles
from app.models.user import UserRole
from app.schemas.category import CategoryDTO, CreateCategoryDTO
from app.services.category_service import CategoryService

router = APIRouter(prefix="/api/categories", tags=["categories"])
admin_only = Depends(require_roles(UserRole.ADMIN))


@router.get("", response_model=list[CategoryDTO])
def get_all_categories(
    service: CategoryService = Depends(get_category_service),
) -> list[CategoryDTO]:
    return [CategoryDTO.model_validate(category) for category in service.find_all()]


@router.get("/search", response_model=list[CategoryDTO])
def search_categories(
    query: str = Query(min_length=1),
    service: CategoryService = Depends(get_category_service),
) -> list[CategoryDTO]:
    return [
        CategoryDTO.model_validate(category) for category in service.search_by_name(query)
    ]


@router.get("/{category_id}", response_model=CategoryDTO)
def get_category_by_id(
    category_id: int, service: CategoryService = Depends(get_category_service)
) -> CategoryDTO:
    category = service.find_by_id(category_id)
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Категория не найдена")
    return CategoryDTO.model_validate(category)


@router.post(
    "",
    response_model=CategoryDTO,
    status_code=status.HTTP_201_CREATED,
    dependencies=[admin_only],
)
def create_category(
    data: CreateCategoryDTO, service: CategoryService = Depends(get_category_service)
) -> CategoryDTO:
    try:
        return CategoryDTO.model_validate(service.create(data))
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.put("/{category_id}", response_model=CategoryDTO, dependencies=[admin_only])
def update_category(
    category_id: int,
    data: CreateCategoryDTO,
    service: CategoryService = Depends(get_category_service),
) -> CategoryDTO:
    category = service.update(category_id, data)
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Категория не найдена")
    return CategoryDTO.model_validate(category)


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[admin_only],
)
def delete_category(
    category_id: int, service: CategoryService = Depends(get_category_service)
) -> None:
    if service.find_by_id(category_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Категория не найдена")
    service.delete_by_id(category_id)
