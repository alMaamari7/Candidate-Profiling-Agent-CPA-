import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from cpa.models.login_session import LoginSession
from cpa.models.user import User
from cpa.repositories.user_repo import UserRepository
from cpa.schemas.user import UserCreateRequest
from cpa.security import hash_password, verify_password
from cpa.services.auth_execptions import EmailAlreadyExistsError, InvalidCredentialsError


def register_user(user_data: UserCreateRequest, session: Session) -> User:
    """Register a new user. Returns the ORM User (with id)."""
    repo = UserRepository(session)

    if repo.email_exists(user_data.email):
        raise EmailAlreadyExistsError()

    user = User(  
        email=user_data.email,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        hashed_password=hash_password(user_data.password),
    )
    repo.add(user)
    session.commit()
    return user



def create_login_session(session: Session, user: User) -> LoginSession:
    """Create a new login session for the user and return it."""
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(UTC).replace(tzinfo=None) + timedelta(days=7)

    login_session = LoginSession(
        user_id=user.id,
        token=token,
        expires_at=expires_at,
    )
    session.add(login_session)
    session.commit()
    return login_session


def login_user(session: Session, email: str, password: str) -> LoginSession:
    """Authenticate user and create a login session. Returns the session."""
    repo = UserRepository(session)
    user = repo.get_by_email(email)
    
    if not user or not verify_password(password, user.hashed_password):
        raise InvalidCredentialsError()

    return create_login_session(session, user)