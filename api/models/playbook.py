from datetime import datetime, timezone

from sqlalchemy import ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.database import Base


class Playbook(Base):
    __tablename__ = "playbooks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    contract_type: Mapped[str] = mapped_column(index=True)  # e.g. "saas", "vendor"
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    entries: Mapped[list["PlaybookEntry"]] = relationship(
        back_populates="playbook",
        cascade="all, delete-orphan",
        order_by="PlaybookEntry.clause_type",
    )


class PlaybookEntry(Base):
    __tablename__ = "playbook_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    playbook_id: Mapped[int] = mapped_column(ForeignKey("playbooks.id"))
    clause_type: Mapped[str] = mapped_column(index=True)  # e.g. "indemnification"
    clause_display_name: Mapped[str]  # e.g. "Indemnification"
    approved_position: Mapped[str] = mapped_column(Text)
    fallback_positions: Mapped[list] = mapped_column(JSON, default=list)
    red_lines: Mapped[list] = mapped_column(JSON, default=list)
    escalation_trigger: Mapped[str] = mapped_column(Text, default="")
    guidance_notes: Mapped[str] = mapped_column(Text, default="")

    playbook: Mapped["Playbook"] = relationship(back_populates="entries")
