from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from cpa.db import get_session
from cpa.schemas.user import UserCreateRequest, UserCreateResponse, UserLoginRequest
from cpa.services.auth_service import login_user, register_user

router = APIRouter(
    prefix="/auth",
    tags=["auth"],  

)

@router.post("/register", response_model=UserCreateResponse, status_code=status.HTTP_201_CREATED)
def register_user_endpoint(
    register_request: UserCreateRequest, 
    db_session: Session = Depends(get_session),
)-> UserCreateResponse:

    """Register a new user."""


    user = register_user(register_request, db_session)

    return UserCreateResponse.model_validate(user)


@router.post("/login", response_model=UserCreateResponse, status_code=status.HTTP_200_OK)
def login_user_endpoint(
    data: UserLoginRequest,
    response: Response,
    db_session: Session = Depends(get_session)
)-> UserCreateResponse:
    """Login user and return a session token."""
    login_session = login_user(db_session, data.email, data.password)

    # Set the session token in a secure HTTP-only cookie
    response.set_cookie(
        key="session_token",
        value=login_session.token,
        httponly=True,
        secure=True,  
        samesite="strict",  
        max_age=7 * 24 * 60 * 60,  
    )

    return UserCreateResponse.model_validate(login_session.user)
    

