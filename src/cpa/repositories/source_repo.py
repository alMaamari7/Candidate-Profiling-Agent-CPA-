from sqlalchemy import select
from sqlalchemy.orm import Session

from cpa.models.source import Source
from cpa.repositories.base_repository import BaseRepository


class SourceRepository(BaseRepository[Source]):
     """Repository for Source model."""
     
     def __init__(self, session: Session) -> None:
        super().__init__(session, Source)



     def get_all_sources_by_user_id(self, user_id: int) -> list[Source]:
        """Get all sources for a specific user."""
        stmt = select(Source).where(Source.user_id == user_id)
        return list(self.session.scalars(stmt).all())



     def find_by_hash(self, user_id: int, content_hash: str) -> Source | None:
        """Find a source by user ID and content hash, or None."""
        stmt = select(Source).where(
            Source.user_id == user_id,
            Source.content_hash == content_hash,
        )
        return self.session.scalars(stmt).first()   
       

    