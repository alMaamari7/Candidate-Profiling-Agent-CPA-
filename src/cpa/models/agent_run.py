from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from cpa.base import Base

if TYPE_CHECKING:
    from cpa.models.extraction import Extraction


class AgentRun(Base):
    __tablename__ = "agent_runs"


    # -------------------------
    # Columns
    # -------------------------
    id: Mapped[int] = mapped_column(primary_key=True)

    extraction_id: Mapped[int] = mapped_column(
        ForeignKey("extractions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Welcher Agent lief (z. B. "extractor", "validator", "consolidator")
    agent_type: Mapped[str] = mapped_column(String(50), nullable=False)

    # Lebenszyklus: pending -> running -> done | error
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
    )

    # Ergebnis (JSON-String) und Fehlermeldung (beide nullable)
    result: Mapped[str | None] = mapped_column(Text, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Observability: Modell + Token-Verbrauch (vom LLM-Provider)
    model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    input_tokens: Mapped[int | None] = mapped_column(nullable=True)
    output_tokens: Mapped[int | None] = mapped_column(nullable=True)

    # Zeitstempel
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # -------------------------
    # Relationships
    # -------------------------
    extraction: Mapped[Extraction] = relationship(back_populates="agent_runs")