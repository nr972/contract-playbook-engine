from pydantic import BaseModel


class ReportRequest(BaseModel):
    analysis_id: int
    format: str = "html"  # "html" or "docx"
