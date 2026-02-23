from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ExtractedClauseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    contract_id: int
    clause_type: str
    clause_title: str
    clause_text: str
    position_in_document: int


class ContractResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    upload_date: datetime
    status: str
    clauses: list[ExtractedClauseResponse] = []


class ContractListResponse(BaseModel):
    """Lighter response for list endpoints (no clauses)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    upload_date: datetime
    status: str


class ExtractionResponse(BaseModel):
    contract_id: int
    status: str
    clauses_extracted: int
    clauses: list[ExtractedClauseResponse] = []
