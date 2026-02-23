import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from api.database import Base, SessionLocal, engine
from api.models.playbook import Playbook, PlaybookEntry
import api.models.contract  # noqa: F401 — register models for table creation
import api.models.analysis  # noqa: F401 — register models for table creation
from api.routers import analysis, contracts, playbooks, reports


def _seed_sample_playbooks(db: Session) -> None:
    """Load sample playbooks from data/sample/ if the DB is empty."""
    if db.query(Playbook).first() is not None:
        return

    sample_dir = Path(__file__).resolve().parent.parent / "data" / "sample"
    for path in sorted(sample_dir.glob("*_playbook.json")):
        data = json.loads(path.read_text())
        playbook = Playbook(
            name=data["name"],
            description=data["description"],
            contract_type=data["contract_type"],
        )
        for entry_data in data.get("entries", []):
            playbook.entries.append(PlaybookEntry(**entry_data))
        db.add(playbook)

    db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ARG001
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        _seed_sample_playbooks(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Contract Playbook Enforcement Engine",
    description=(
        "Review incoming contracts against your negotiation playbook. "
        "Flags deviations, suggests fallback clauses, and generates "
        "risk-tiered deviation reports."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(playbooks.router, prefix="/api/v1")
app.include_router(contracts.router, prefix="/api/v1")
app.include_router(analysis.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
