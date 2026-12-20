"""REST-контроллер пользователей (аналог UserController.java)."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_user_service
from app.schemas.user import CreateUserDTO, UserDTO
from app.services.impl.user_service_impl import UserServiceImpl

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("", response_model=list[UserDTO])
def get_all_users(service: UserServiceImpl = Depends(get_user_service)) -> list[UserDTO]:
    return [UserDTO.model_validate(user) for user in service.find_all()]


@router.get("/email/{email}", response_model=UserDTO)
def get_user_by_email(
    email: str, service: UserServiceImpl = Depends(get_user_service)
) -> UserDTO:
    user = service.find_by_email(email)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Пользователь не найден")
    return UserDTO.model_validate(user)


@router.get("/{user_id}", response_model=UserDTO)
def get_user_by_id(
    user_id: int, service: UserServiceImpl = Depends(get_user_service)
) -> UserDTO:
    user = service.find_by_id(user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Пользователь не найден")
    return UserDTO.model_validate(user)


@router.post("", response_model=UserDTO, status_code=status.HTTP_201_CREATED)
def create_user(
    data: CreateUserDTO, service: UserServiceImpl = Depends(get_user_service)
) -> UserDTO:
    try:
        return UserDTO.model_validate(service.create_user(data))
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.put("/{user_id}", response_model=UserDTO)
def update_user(
    user_id: int,
    data: CreateUserDTO,
    service: UserServiceImpl = Depends(get_user_service),
) -> UserDTO:
    user = service.update_user(user_id, data)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Пользователь не найден")
    return UserDTO.model_validate(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int, service: UserServiceImpl = Depends(get_user_service)
) -> None:
    if service.find_by_id(user_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Пользователь не найден")
    service.delete_by_id(user_id)
