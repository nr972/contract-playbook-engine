from datetime import datetime

from pydantic import BaseModel, ConfigDict


# --- PlaybookEntry schemas ---


class PlaybookEntryBase(BaseModel):
    clause_type: str
    clause_display_name: str
    approved_position: str
    fallback_positions: list[str] = []
    red_lines: list[str] = []
    escalation_trigger: str = ""
    guidance_notes: str = ""


class PlaybookEntryCreate(PlaybookEntryBase):
    pass


class PlaybookEntryUpdate(BaseModel):
    clause_type: str | None = None
    clause_display_name: str | None = None
    approved_position: str | None = None
    fallback_positions: list[str] | None = None
    red_lines: list[str] | None = None
    escalation_trigger: str | None = None
    guidance_notes: str | None = None


class PlaybookEntryResponse(PlaybookEntryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    playbook_id: int


# --- Playbook schemas ---


class PlaybookBase(BaseModel):
    name: str
    description: str = ""
    contract_type: str


class PlaybookCreate(PlaybookBase):
    entries: list[PlaybookEntryCreate] = []


class PlaybookUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    contract_type: str | None = None


class PlaybookResponse(PlaybookBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    entries: list[PlaybookEntryResponse] = []


class PlaybookListResponse(PlaybookBase):
    """Lighter response for list endpoints (no entries)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
