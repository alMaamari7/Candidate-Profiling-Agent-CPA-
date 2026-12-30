from datetime import UTC, datetime

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from cpa.db import get_session
from cpa.models.user import User
from cpa.repositories.login_session_repo import LoginSessionRepository
from cpa.repositories.user_repo import UserRepository


def get_current_user(
        request: Request,
        session: Session = Depends(get_session),
        ) -> User:
    """Get the user associated with a login session token, or None."""
    token = request.cookies.get("session_token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Not authenticated")
    login_session_repo = LoginSessionRepository(session)
    login_session = login_session_repo.find_by_token(token) 

    if not login_session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Not authenticated")

    if login_session.revoked_at is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session revoked",
        )

    if login_session.expires_at < datetime.now(UTC).replace(tzinfo=None):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired",
        )

    user_repo = UserRepository(session)
    user = user_repo.get(login_session.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    return user

    