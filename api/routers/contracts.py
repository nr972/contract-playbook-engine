import os

from fastapi import APIRouter, Depends, Header, HTTPException, UploadFile
from sqlalchemy.orm import Session

from api.dependencies import get_db
from api.models.contract import Contract, ExtractedClause
from api.schemas.contract import (
    ContractListResponse,
    ContractResponse,
    ExtractionResponse,
)
from api.services.clause_extractor import extract_clauses
from api.services.document_parser import extract_text_from_docx

router = APIRouter(prefix="/contracts", tags=["contracts"])

MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE_BYTES", str(10 * 1024 * 1024)))  # 10MB
ALLOWED_CONTENT_TYPES = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def _get_api_key(x_api_key: str | None = Header(None)) -> str:
    """Extract Anthropic API key from header or environment."""
    key = x_api_key or os.getenv("ANTHROPIC_API_KEY", "")
    if not key:
        raise HTTPException(
            status_code=401,
            detail="Anthropic API key required. Pass via X-Api-Key header or set ANTHROPIC_API_KEY env var.",
        )
    return key


@router.post("/upload", response_model=ContractResponse, status_code=201)
async def upload_contract(
    file: UploadFile,
    db: Session = Depends(get_db),
) -> Contract:
    """Upload a .docx contract file. Extracts and stores the raw text."""
    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".docx"):
        raise HTTPException(
            status_code=400,
            detail="Only .docx files are accepted.",
        )

    # Validate content type (some clients may not set it, so also check extension)
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        # Allow if content type is generic (octet-stream) since extension was validated
        if file.content_type != "application/octet-stream":
            raise HTTPException(
                status_code=400,
                detail=f"Invalid content type: {file.content_type}. Only .docx files are accepted.",
            )

    # Read and validate file size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024 * 1024)}MB.",
        )

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Extract text from .docx
    try:
        raw_text = extract_text_from_docx(content)
    except Exception:
        raise HTTPException(
            status_code=422,
            detail="Failed to parse .docx file. Ensure it is a valid Word document.",
        )

    if not raw_text.strip():
        raise HTTPException(
            status_code=422,
            detail="The uploaded document contains no extractable text.",
        )

    contract = Contract(
        filename=file.filename,
        raw_text=raw_text,
        status="uploaded",
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)
    return contract


@router.post(
    "/{contract_id}/extract",
    response_model=ExtractionResponse,
)
def extract_contract_clauses(
    contract_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(_get_api_key),
) -> dict:
    """Trigger LLM-based clause extraction for a previously uploaded contract."""
    contract = db.get(Contract, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    if contract.status not in ("uploaded", "extracted", "error"):
        raise HTTPException(
            status_code=409,
            detail=f"Contract is currently '{contract.status}'. Cannot re-extract.",
        )

    # Clear any previous clauses
    db.query(ExtractedClause).filter(
        ExtractedClause.contract_id == contract_id
    ).delete()
    contract.status = "extracting"
    db.commit()

    try:
        clause_dicts = extract_clauses(contract.raw_text, api_key)
    except Exception as e:
        contract.status = "error"
        db.commit()
        raise HTTPException(
            status_code=502,
            detail=f"Clause extraction failed: {e}",
        )

    for cd in clause_dicts:
        clause = ExtractedClause(
            contract_id=contract_id,
            clause_type=cd["clause_type"],
            clause_title=cd["clause_title"],
            clause_text=cd["clause_text"],
            position_in_document=cd["position_in_document"],
        )
        db.add(clause)

    contract.status = "extracted"
    db.commit()
    db.refresh(contract)

    return {
        "contract_id": contract.id,
        "status": contract.status,
        "clauses_extracted": len(contract.clauses),
        "clauses": contract.clauses,
    }


@router.get("/", response_model=list[ContractListResponse])
def list_contracts(db: Session = Depends(get_db)) -> list[Contract]:
    return db.query(Contract).order_by(Contract.upload_date.desc()).all()


@router.get("/{contract_id}", response_model=ContractResponse)
def get_contract(contract_id: int, db: Session = Depends(get_db)) -> Contract:
    contract = db.get(Contract, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract


@router.delete("/{contract_id}", status_code=204)
def delete_contract(contract_id: int, db: Session = Depends(get_db)) -> None:
    contract = db.get(Contract, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    db.delete(contract)
    db.commit()
