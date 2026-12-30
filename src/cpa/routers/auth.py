from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from cpa.config import get_settings
from cpa.db import get_session
from cpa.dependencies import get_current_user
from cpa.models.user import User
from cpa.schemas.user import UserCreateRequest, UserCreateResponse, UserLoginRequest
from cpa.services.auth_service import create_login_session, login_user, register_user

router = APIRouter(
    prefix="/auth",
    tags=["auth"],  

)

@router.post("/register", response_model=UserCreateResponse, status_code=status.HTTP_201_CREATED)
def register_user_endpoint(
    register_request: UserCreateRequest,
    response: Response,                              # ← NEU
    db_session: Session = Depends(get_session),
) -> UserCreateResponse:
    """Register a new user and log them in."""
    settings = get_settings()

    user = register_user(register_request, db_session)              # 1. User anlegen
    login_session = create_login_session(db_session, user)          # 2. Session

    response.set_cookie(                                            # 3. Cookie
        key="session_token",
        value=login_session.token,
        httponly=True,
        secure= not settings.debug,
        samesite="strict",
        max_age=7 * 24 * 60 * 60,
    )

    return UserCreateResponse.model_validate(user) 

@router.post("/login", response_model=UserCreateResponse, status_code=status.HTTP_200_OK)
def login_user_endpoint(
    data: UserLoginRequest,
    response: Response,
    db_session: Session = Depends(get_session)
)-> UserCreateResponse:
    """Login user and return a session token."""
    login_session = login_user(db_session, data.email, data.password)
    settings = get_settings()
    # Set the session token in a secure HTTP-only cookie
    response.set_cookie(
        key="session_token",
        value=login_session.token,
        httponly=True,
        secure=not settings.debug,  
        samesite="strict",  
        max_age=7 * 24 * 60 * 60,  
    )

    return UserCreateResponse.model_validate(login_session.user)



@router.get("/me",
             response_model=UserCreateResponse,
               status_code=status.HTTP_200_OK)
def me(
    user: User = Depends(get_current_user)
) -> UserCreateResponse:
    """Get the currently logged-in user."""
    # This would typically be implemented to retrieve the user based on the session token
    # For now, we'll just return a placeholder
    return UserCreateResponse.model_validate(user)

