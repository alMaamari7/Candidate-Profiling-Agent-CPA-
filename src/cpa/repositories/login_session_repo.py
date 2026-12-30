from sqlalchemy import select
from sqlalchemy.orm import Session

from cpa.models.login_session import LoginSession
from cpa.repositories.base_repository import BaseRepository


class LoginSessionRepository(BaseRepository[LoginSession]):


    def __init__(self, session: Session):
        super().__init__(session, LoginSession)

    def find_by_token(self, token: str) -> LoginSession | None:
        """Find a login session by token, or None."""
        stmt = select(LoginSession).where(LoginSession.token == token)
        return self.session.scalars(stmt).first()
        

