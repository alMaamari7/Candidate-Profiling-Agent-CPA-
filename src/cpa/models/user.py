from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from cpa.base import Base

if TYPE_CHECKING:
    from cpa.models.login_session import LoginSession
    from cpa.models.source import Source


class User(Base):
    __tablename__ = "users"

    # -------------------------
    # Columns
    # -------------------------

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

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

    sources: Mapped[list[Source]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    login_sessions: Mapped[list[LoginSession]] = relationship(
    back_populates="user",
    cascade="all, delete-orphan",
)