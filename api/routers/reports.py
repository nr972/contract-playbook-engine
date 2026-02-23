from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse, Response
from sqlalchemy.orm import Session

from api.dependencies import get_db
from api.models.analysis import Analysis
from api.services.report_generator import generate_html_report, generate_word_report

router = APIRouter(prefix="/reports", tags=["reports"])


def _get_analysis_data(analysis_id: int, db: Session) -> dict:
    """Load an analysis with all related data for report generation."""
    analysis = db.get(Analysis, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    if analysis.status != "complete":
        raise HTTPException(
            status_code=409,
            detail=f"Analysis is '{analysis.status}'. Reports can only be generated for completed analyses.",
        )

    deviations = []
    for d in analysis.deviations:
        deviations.append({
            "clause_type": d.clause_type,
            "risk_tier": d.risk_tier,
            "deviation_summary": d.deviation_summary,
            "contract_position": d.contract_position,
            "playbook_position": d.playbook_position,
            "suggested_fallback": d.suggested_fallback,
            "is_red_line_violation": d.is_red_line_violation,
            "requires_escalation": d.requires_escalation,
            "reasoning": d.reasoning,
        })

    return {
        "contract_filename": analysis.contract.filename if analysis.contract else "Unknown",
        "playbook_name": analysis.playbook.name if analysis.playbook else "Unknown",
        "analysis_date": analysis.completed_at.strftime("%Y-%m-%d %H:%M UTC") if analysis.completed_at else "N/A",
        "overall_risk_tier": analysis.overall_risk_tier,
        "summary": analysis.summary,
        "deviations": deviations,
    }


@router.get("/{analysis_id}/html", response_class=HTMLResponse)
def get_html_report(analysis_id: int, db: Session = Depends(get_db)) -> HTMLResponse:
    """Generate and return an HTML deviation report."""
    data = _get_analysis_data(analysis_id, db)
    html = generate_html_report(**data)
    return HTMLResponse(content=html)


@router.get("/{analysis_id}/docx")
def get_word_report(analysis_id: int, db: Session = Depends(get_db)) -> Response:
    """Generate and return a Word (.docx) deviation report."""
    data = _get_analysis_data(analysis_id, db)
    docx_bytes = generate_word_report(**data)

    filename = f"deviation_report_{analysis_id}.docx"
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
