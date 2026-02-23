from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.dependencies import get_db
from api.models.playbook import Playbook, PlaybookEntry
from api.schemas.playbook import (
    PlaybookCreate,
    PlaybookEntryCreate,
    PlaybookEntryResponse,
    PlaybookEntryUpdate,
    PlaybookListResponse,
    PlaybookResponse,
    PlaybookUpdate,
)

router = APIRouter(prefix="/playbooks", tags=["playbooks"])


@router.post("/", response_model=PlaybookResponse, status_code=201)
def create_playbook(payload: PlaybookCreate, db: Session = Depends(get_db)) -> Playbook:
    playbook = Playbook(
        name=payload.name,
        description=payload.description,
        contract_type=payload.contract_type,
    )
    for entry_data in payload.entries:
        entry = PlaybookEntry(**entry_data.model_dump())
        playbook.entries.append(entry)
    db.add(playbook)
    db.commit()
    db.refresh(playbook)
    return playbook


@router.get("/", response_model=list[PlaybookListResponse])
def list_playbooks(db: Session = Depends(get_db)) -> list[Playbook]:
    return db.query(Playbook).order_by(Playbook.name).all()


@router.get("/{playbook_id}", response_model=PlaybookResponse)
def get_playbook(playbook_id: int, db: Session = Depends(get_db)) -> Playbook:
    playbook = db.get(Playbook, playbook_id)
    if not playbook:
        raise HTTPException(status_code=404, detail="Playbook not found")
    return playbook


@router.patch("/{playbook_id}", response_model=PlaybookResponse)
def update_playbook(
    playbook_id: int, payload: PlaybookUpdate, db: Session = Depends(get_db)
) -> Playbook:
    playbook = db.get(Playbook, playbook_id)
    if not playbook:
        raise HTTPException(status_code=404, detail="Playbook not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(playbook, field, value)
    db.commit()
    db.refresh(playbook)
    return playbook


@router.delete("/{playbook_id}", status_code=204)
def delete_playbook(playbook_id: int, db: Session = Depends(get_db)) -> None:
    playbook = db.get(Playbook, playbook_id)
    if not playbook:
        raise HTTPException(status_code=404, detail="Playbook not found")
    db.delete(playbook)
    db.commit()


# --- PlaybookEntry endpoints ---


@router.post(
    "/{playbook_id}/entries",
    response_model=PlaybookEntryResponse,
    status_code=201,
)
def add_entry(
    playbook_id: int,
    payload: PlaybookEntryCreate,
    db: Session = Depends(get_db),
) -> PlaybookEntry:
    playbook = db.get(Playbook, playbook_id)
    if not playbook:
        raise HTTPException(status_code=404, detail="Playbook not found")
    entry = PlaybookEntry(playbook_id=playbook_id, **payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.patch(
    "/{playbook_id}/entries/{entry_id}",
    response_model=PlaybookEntryResponse,
)
def update_entry(
    playbook_id: int,
    entry_id: int,
    payload: PlaybookEntryUpdate,
    db: Session = Depends(get_db),
) -> PlaybookEntry:
    entry = (
        db.query(PlaybookEntry)
        .filter(PlaybookEntry.id == entry_id, PlaybookEntry.playbook_id == playbook_id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Playbook entry not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{playbook_id}/entries/{entry_id}", status_code=204)
def delete_entry(
    playbook_id: int, entry_id: int, db: Session = Depends(get_db)
) -> None:
    entry = (
        db.query(PlaybookEntry)
        .filter(PlaybookEntry.id == entry_id, PlaybookEntry.playbook_id == playbook_id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Playbook entry not found")
    db.delete(entry)
    db.commit()
