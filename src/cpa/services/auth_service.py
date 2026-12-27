from sqlalchemy.orm import Session

from cpa.models.user import User
from cpa.repositories.user_repo import UserRepository
from cpa.schemas.user import UserCreateRequest
from cpa.security import hash_password
from cpa.services.auth_execptions import EmailAlreadyExistsError, PasswordsDoNotMatchError


def register_user(user_data: UserCreateRequest, session: Session) -> User:
    """Register a new user. Returns the ORM User (with id)."""
    repo = UserRepository(session)

    if repo.email_exists(user_data.email):
        raise EmailAlreadyExistsError(f"Email already registered: {user_data.email}")

    if user_data.password != user_data.repeat_password:
        raise PasswordsDoNotMatchError(f"Passwords do not match for email: {user_data.password}")

    user = User(
        email=user_data.email,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        hashed_password=hash_password(user_data.password),
    )
    repo.add(user)
    session.commit()
    return user