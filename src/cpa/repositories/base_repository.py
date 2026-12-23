"""Generic base repository."""





from sqlalchemy import select
from sqlalchemy.orm import Session

from cpa.base import Base


class BaseRepository[T: Base]:
    """Generic CRUD repository for a single ORM model."""

    def __init__(self, session: Session, model: type[T]) -> None:
        self.session = session
        self.model = model

    def get(self, obj_id: int) -> T | None:
        """Fetch one instance by primary key, or None."""
        return self.session.get(self.model, obj_id)

    def add(self, obj: T) -> T:
        """Persist a new instance (flush only, no commit)."""
        self.session.add(obj)
        self.session.flush()
        return obj

    def delete(self, obj: T) -> None:
        """Delete an instance (flush only, no commit)."""
        self.session.delete(obj)
        self.session.flush()

    def list(self) -> list[T]:
        """List all instances of this model."""
        stmt = select(self.model)
        return list(self.session.scalars(stmt).all())