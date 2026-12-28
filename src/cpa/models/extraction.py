from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from cpa.base import Base

if TYPE_CHECKING:
    from cpa.models.agent_run import AgentRun
    from cpa.models.source import Source


class Extraction(Base):
    __tablename__ = "extractions"



    # -------------------------
    # Columns
    # -------------------------

    id: Mapped[int] = mapped_column(primary_key=True)

    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    content: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # -------------------------
    # Relationships
    # -------------------------
    source: Mapped[Source] = relationship(back_populates="extractions")

    agent_runs: Mapped[list[AgentRun]] = relationship(
        back_populates="extraction",
        cascade="all, delete-orphan",
    )