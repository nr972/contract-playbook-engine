from datetime import datetime, timezone

from sqlalchemy import Boolean, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(primary_key=True)
    contract_id: Mapped[int] = mapped_column(ForeignKey("contracts.id"))
    playbook_id: Mapped[int] = mapped_column(ForeignKey("playbooks.id"))
    status: Mapped[str] = mapped_column(
        default="pending"
    )  # pending, analyzing, complete, error
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    completed_at: Mapped[datetime | None] = mapped_column(default=None)
    overall_risk_tier: Mapped[str] = mapped_column(default="")  # green, yellow, red
    summary: Mapped[str] = mapped_column(Text, default="")

    contract: Mapped["Contract"] = relationship()  # type: ignore[name-defined]  # noqa: F821
    playbook: Mapped["Playbook"] = relationship()  # type: ignore[name-defined]  # noqa: F821
    deviations: Mapped[list["DeviationResult"]] = relationship(
        back_populates="analysis",
        cascade="all, delete-orphan",
        order_by="DeviationResult.id",
    )


class DeviationResult(Base):
    __tablename__ = "deviation_results"

    id: Mapped[int] = mapped_column(primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analyses.id"))
    clause_id: Mapped[int | None] = mapped_column(
        ForeignKey("extracted_clauses.id"), default=None
    )
    clause_type: Mapped[str]
    risk_tier: Mapped[str]  # green, yellow, red
    deviation_summary: Mapped[str] = mapped_column(Text, default="")
    contract_position: Mapped[str] = mapped_column(Text, default="")
    playbook_position: Mapped[str] = mapped_column(Text, default="")
    suggested_fallback: Mapped[str] = mapped_column(Text, default="")
    is_red_line_violation: Mapped[bool] = mapped_column(Boolean, default=False)
    requires_escalation: Mapped[bool] = mapped_column(Boolean, default=False)
    reasoning: Mapped[str] = mapped_column(Text, default="")

    analysis: Mapped["Analysis"] = relationship(back_populates="deviations")
    clause: Mapped["ExtractedClause | None"] = relationship()  # type: ignore[name-defined]  # noqa: F821
