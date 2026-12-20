"""REST-контроллер выдач книг."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user, get_loan_service, require_roles
from app.models.user import User, UserRole
from app.schemas.loan import CreateLoanDTO, LoanDTO
from app.services.loan_service import LoanService

router = APIRouter(prefix="/api/loans", tags=["loans"])
staff_only = Depends(require_roles(UserRole.ADMIN, UserRole.LIBRARIAN))


@router.get("", response_model=list[LoanDTO], dependencies=[staff_only])
def get_all_loans(service: LoanService = Depends(get_loan_service)) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_all()]


@router.get("/overdue", response_model=list[LoanDTO], dependencies=[staff_only])
def get_overdue_loans(service: LoanService = Depends(get_loan_service)) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_overdue_loans()]


@router.get("/my", response_model=list[LoanDTO])
def get_my_loans(
    current_user: User = Depends(get_current_user),
    service: LoanService = Depends(get_loan_service),
) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_by_user_id(current_user.id)]


@router.get("/user/{user_id}", response_model=list[LoanDTO])
def get_user_loans(
    user_id: int,
    current_user: User = Depends(get_current_user),
    service: LoanService = Depends(get_loan_service),
) -> list[LoanDTO]:
    is_staff = current_user.role in (UserRole.ADMIN, UserRole.LIBRARIAN)
    if not is_staff and user_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Недостаточно прав")
    return [LoanDTO.from_entity(loan) for loan in service.find_by_user_id(user_id)]


@router.get("/book/{book_id}", response_model=list[LoanDTO], dependencies=[staff_only])
def get_book_loans(
    book_id: int, service: LoanService = Depends(get_loan_service)
) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_by_book_id(book_id)]


@router.get("/{loan_id}", response_model=LoanDTO)
def get_loan_by_id(
    loan_id: int,
    current_user: User = Depends(get_current_user),
    service: LoanService = Depends(get_loan_service),
) -> LoanDTO:
    loan = service.find_by_id(loan_id)
    if loan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Выдача не найдена")
    is_staff = current_user.role in (UserRole.ADMIN, UserRole.LIBRARIAN)
    if not is_staff and loan.user_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Недостаточно прав")
    return LoanDTO.from_entity(loan)


@router.post(
    "",
    response_model=LoanDTO,
    status_code=status.HTTP_201_CREATED,
    dependencies=[staff_only],
)
def issue_loan(
    data: CreateLoanDTO, service: LoanService = Depends(get_loan_service)
) -> LoanDTO:
    try:
        return LoanDTO.from_entity(service.issue_loan(data))
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.post("/{loan_id}/return", response_model=LoanDTO, dependencies=[staff_only])
def return_loan(
    loan_id: int, service: LoanService = Depends(get_loan_service)
) -> LoanDTO:
    try:
        return LoanDTO.from_entity(service.return_loan(loan_id))
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
