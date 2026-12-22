from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from cpa.base import Base

if TYPE_CHECKING:
    from cpa.models.extraction import Extraction
    from cpa.models.user import User


class Source(Base):
    __tablename__ = "sources"

    # -------------------------
    # Columns
    # -------------------------

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    kind: Mapped[str] = mapped_column(String(20), nullable=False)

    # location: Pfad auf Disk ODER URL. None bei kind=text (Text → sofort Extraction).
    location: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
    )

    size_bytes: Mapped[int | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # -------------------------
    # Relationships
    # -------------------------
    user: Mapped[User] = relationship(back_populates="sources")
    extractions: Mapped[list[Extraction]] = relationship(
        back_populates="source",
        cascade="all, delete-orphan",
    )