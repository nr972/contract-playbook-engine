import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from api.dependencies import get_db
from api.models.analysis import Analysis, DeviationResult
from api.models.contract import Contract
from api.models.playbook import Playbook
from api.schemas.analysis import (
    AnalysisListResponse,
    AnalysisRequest,
    AnalysisResponse,
)
from api.services.deviation_analyzer import (
    analyze_clause,
    compute_overall_risk_tier,
    generate_executive_summary,
)

router = APIRouter(prefix="/analyses", tags=["analyses"])


def _get_api_key(x_api_key: str | None = Header(None)) -> str:
    key = x_api_key or os.getenv("ANTHROPIC_API_KEY", "")
    if not key:
        raise HTTPException(
            status_code=401,
            detail="Anthropic API key required. Pass via X-Api-Key header or set ANTHROPIC_API_KEY env var.",
        )
    return key


@router.post("/", response_model=AnalysisResponse, status_code=201)
def run_analysis(
    payload: AnalysisRequest,
    db: Session = Depends(get_db),
    api_key: str = Depends(_get_api_key),
) -> Analysis:
    """Run a deviation analysis: compare a contract's extracted clauses against a playbook."""
    # Validate contract exists and has extracted clauses
    contract = db.get(Contract, payload.contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    if not contract.clauses:
        raise HTTPException(
            status_code=409,
            detail="Contract has no extracted clauses. Run clause extraction first.",
        )

    # Validate playbook exists
    playbook = db.get(Playbook, payload.playbook_id)
    if not playbook:
        raise HTTPException(status_code=404, detail="Playbook not found")

    # Build a lookup of playbook entries by clause_type
    playbook_lookup: dict[str, dict] = {}
    for entry in playbook.entries:
        playbook_lookup[entry.clause_type] = {
            "clause_display_name": entry.clause_display_name,
            "approved_position": entry.approved_position,
            "fallback_positions": entry.fallback_positions,
            "red_lines": entry.red_lines,
            "escalation_trigger": entry.escalation_trigger,
            "guidance_notes": entry.guidance_notes,
        }

    # Create the analysis record
    analysis = Analysis(
        contract_id=contract.id,
        playbook_id=playbook.id,
        status="analyzing",
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    # Update contract status
    contract.status = "analyzing"
    db.commit()

    try:
        deviation_dicts: list[dict] = []
        for clause in contract.clauses:
            playbook_entry = playbook_lookup.get(clause.clause_type)

            result = analyze_clause(
                clause_type=clause.clause_type,
                clause_title=clause.clause_title,
                clause_text=clause.clause_text,
                playbook_entry=playbook_entry,
                api_key=api_key,
            )
            result["clause_id"] = clause.id
            deviation_dicts.append(result)

        # Save deviation results
        for dev in deviation_dicts:
            deviation = DeviationResult(
                analysis_id=analysis.id,
                clause_id=dev.get("clause_id"),
                clause_type=dev["clause_type"],
                risk_tier=dev["risk_tier"],
                deviation_summary=dev["deviation_summary"],
                contract_position=dev["contract_position"],
                playbook_position=dev["playbook_position"],
                suggested_fallback=dev["suggested_fallback"],
                is_red_line_violation=dev["is_red_line_violation"],
                requires_escalation=dev["requires_escalation"],
                reasoning=dev["reasoning"],
            )
            db.add(deviation)

        analysis.overall_risk_tier = compute_overall_risk_tier(deviation_dicts)
        analysis.summary = generate_executive_summary(deviation_dicts)
        analysis.status = "complete"
        analysis.completed_at = datetime.now(timezone.utc)
        contract.status = "complete"

    except Exception as e:
        analysis.status = "error"
        contract.status = "error"
        db.commit()
        raise HTTPException(status_code=502, detail=f"Analysis failed: {e}")

    db.commit()
    db.refresh(analysis)
    return analysis


@router.get("/", response_model=list[AnalysisListResponse])
def list_analyses(db: Session = Depends(get_db)) -> list[Analysis]:
    return db.query(Analysis).order_by(Analysis.created_at.desc()).all()


@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)) -> Analysis:
    analysis = db.get(Analysis, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


@router.delete("/{analysis_id}", status_code=204)
def delete_analysis(analysis_id: int, db: Session = Depends(get_db)) -> None:
    analysis = db.get(Analysis, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    db.delete(analysis)
    db.commit()
