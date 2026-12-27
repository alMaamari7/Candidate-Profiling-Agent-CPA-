from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from cpa.db import get_session
from cpa.schemas.user import UserCreateRequest, UserCreateResponse
from cpa.services.auth_service import register_user

router = APIRouter(
    prefix="/auth",
    tags=["auth"],  

)

@router.post("/register", response_model=UserCreateResponse, status_code=201)
def register_user_endpoint(
    register_request: UserCreateRequest, 
    db_session: Session = Depends(get_session),
)-> UserCreateResponse:

    """Register a new user."""


    user = register_user(register_request, db_session)

    return UserCreateResponse.model_validate(user)

