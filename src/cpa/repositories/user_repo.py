
from sqlalchemy import select
from sqlalchemy.orm import Session

from cpa.models import User
from cpa.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
     """Repository for User model."""
     
     
     
     def __init__(self, session: Session) -> None:
        super().__init__(session, User)


     def get_by_email(self, email: str) -> User | None:
        """Find a user by email, or None."""
        stmt = select(User).where(User.email == email)
        return self.session.scalars(stmt).first()




     def email_exists(self, email: str) -> bool:
        """True if any user has this email."""
        stmt = select(User.id).where(User.email == email)
        return self.session.scalars(stmt).first() is not None