"""REST-контроллер выдач книг."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_loan_service
from app.schemas.loan import CreateLoanDTO, LoanDTO
from app.services.loan_service import LoanService

router = APIRouter(prefix="/api/loans", tags=["loans"])


@router.get("", response_model=list[LoanDTO])
def get_all_loans(service: LoanService = Depends(get_loan_service)) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_all()]


@router.get("/overdue", response_model=list[LoanDTO])
def get_overdue_loans(service: LoanService = Depends(get_loan_service)) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_overdue_loans()]


@router.get("/user/{user_id}", response_model=list[LoanDTO])
def get_user_loans(
    user_id: int, service: LoanService = Depends(get_loan_service)
) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_by_user_id(user_id)]


@router.get("/{loan_id}", response_model=LoanDTO)
def get_loan_by_id(
    loan_id: int, service: LoanService = Depends(get_loan_service)
) -> LoanDTO:
    loan = service.find_by_id(loan_id)
    if loan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Выдача не найдена")
    return LoanDTO.from_entity(loan)


@router.post("", response_model=LoanDTO, status_code=status.HTTP_201_CREATED)
def issue_loan(
    data: CreateLoanDTO, service: LoanService = Depends(get_loan_service)
) -> LoanDTO:
    try:
        return LoanDTO.from_entity(service.issue_loan(data))
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.post("/{loan_id}/return", response_model=LoanDTO)
def return_loan(
    loan_id: int, service: LoanService = Depends(get_loan_service)
) -> LoanDTO:
    try:
        return LoanDTO.from_entity(service.return_loan(loan_id))
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
