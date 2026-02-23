from datetime import datetime, timezone

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.database import Base


class Contract(Base):
    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str]
    upload_date: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    raw_text: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(
        default="uploaded"
    )  # uploaded, extracting, extracted, analyzing, complete, error

    clauses: Mapped[list["ExtractedClause"]] = relationship(
        back_populates="contract",
        cascade="all, delete-orphan",
        order_by="ExtractedClause.position_in_document",
    )


class ExtractedClause(Base):
    __tablename__ = "extracted_clauses"

    id: Mapped[int] = mapped_column(primary_key=True)
    contract_id: Mapped[int] = mapped_column(ForeignKey("contracts.id"))
    clause_type: Mapped[str] = mapped_column(index=True)
    clause_title: Mapped[str] = mapped_column(default="")
    clause_text: Mapped[str] = mapped_column(Text)
    position_in_document: Mapped[int] = mapped_column(default=0)

    contract: Mapped["Contract"] = relationship(back_populates="clauses")
