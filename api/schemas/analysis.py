from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AnalysisRequest(BaseModel):
    contract_id: int
    playbook_id: int


class DeviationResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    analysis_id: int
    clause_id: int | None
    clause_type: str
    risk_tier: str
    deviation_summary: str
    contract_position: str
    playbook_position: str
    suggested_fallback: str
    is_red_line_violation: bool
    requires_escalation: bool
    reasoning: str


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    contract_id: int
    playbook_id: int
    status: str
    created_at: datetime
    completed_at: datetime | None
    overall_risk_tier: str
    summary: str
    deviations: list[DeviationResultResponse] = []


class AnalysisListResponse(BaseModel):
    """Lighter response for list endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    contract_id: int
    playbook_id: int
    status: str
    created_at: datetime
    completed_at: datetime | None
    overall_risk_tier: str
