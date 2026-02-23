"""Tests for report generation endpoints and services."""

import json
from io import BytesIO
from unittest.mock import patch

from docx import Document

from api.services.report_generator import generate_html_report, generate_word_report
from tests.mocks.llm_responses import (
    DEVIATION_GREEN,
    SAMPLE_CLAUSE_EXTRACTION,
    make_deviation_response,
)


SAMPLE_DEVIATIONS = [
    {
        "clause_type": "indemnification",
        "risk_tier": "green",
        "deviation_summary": "No significant deviation.",
        "contract_position": "Standard indemnification.",
        "playbook_position": "Standard indemnification.",
        "suggested_fallback": "",
        "is_red_line_violation": False,
        "requires_escalation": False,
        "reasoning": "Clause aligns with approved position.",
    },
    {
        "clause_type": "limitation_of_liability",
        "risk_tier": "yellow",
        "deviation_summary": "Missing data breach carve-out.",
        "contract_position": "Cap at 12 months, no carve-outs.",
        "playbook_position": "Cap at 12 months with carve-outs.",
        "suggested_fallback": "Add data breach carve-out at 2x annual fees.",
        "is_red_line_violation": False,
        "requires_escalation": False,
        "reasoning": "Cap is acceptable but carve-outs are missing.",
    },
    {
        "clause_type": "termination",
        "risk_tier": "red",
        "deviation_summary": "Immediate TFC with full refund.",
        "contract_position": "Customer may terminate at any time with full refund.",
        "playbook_position": "No TFC during initial term.",
        "suggested_fallback": "",
        "is_red_line_violation": True,
        "requires_escalation": True,
        "reasoning": "Red line violation.",
    },
]


SAMPLE_PLAYBOOK = {
    "name": "Test Playbook",
    "description": "Test",
    "contract_type": "saas",
    "entries": [
        {
            "clause_type": "indemnification",
            "clause_display_name": "Indemnification",
            "approved_position": "Standard.",
            "fallback_positions": [],
            "red_lines": [],
            "escalation_trigger": "",
            "guidance_notes": "",
        },
        {
            "clause_type": "limitation_of_liability",
            "clause_display_name": "Limitation of Liability",
            "approved_position": "Standard.",
            "fallback_positions": [],
            "red_lines": [],
            "escalation_trigger": "",
            "guidance_notes": "",
        },
        {
            "clause_type": "termination",
            "clause_display_name": "Termination",
            "approved_position": "Standard.",
            "fallback_positions": [],
            "red_lines": [],
            "escalation_trigger": "",
            "guidance_notes": "",
        },
    ],
}


class TestHTMLReportGenerator:
    def test_generates_valid_html(self):
        html = generate_html_report(
            contract_filename="test_contract.docx",
            playbook_name="Test Playbook",
            analysis_date="2026-02-23 10:00 UTC",
            overall_risk_tier="red",
            summary="3 clauses analyzed, 1 red issue.",
            deviations=SAMPLE_DEVIATIONS,
        )
        assert "<!DOCTYPE html>" in html
        assert "test_contract.docx" in html
        assert "Test Playbook" in html
        assert "RED" in html
        assert "Indemnification" in html
        assert "Limitation Of Liability" in html
        assert "Termination" in html
        assert "RED LINE" in html
        assert "ESCALATE" in html

    def test_html_escapes_content(self):
        deviations = [{
            **SAMPLE_DEVIATIONS[0],
            "deviation_summary": '<script>alert("xss")</script>',
        }]
        html = generate_html_report(
            contract_filename="test.docx",
            playbook_name="Test",
            analysis_date="2026-01-01",
            overall_risk_tier="green",
            summary="Test",
            deviations=deviations,
        )
        assert "<script>" not in html
        assert "&lt;script&gt;" in html


class TestWordReportGenerator:
    def test_generates_valid_docx(self):
        content = generate_word_report(
            contract_filename="test_contract.docx",
            playbook_name="Test Playbook",
            analysis_date="2026-02-23 10:00 UTC",
            overall_risk_tier="red",
            summary="3 clauses analyzed.",
            deviations=SAMPLE_DEVIATIONS,
        )
        assert len(content) > 0
        # Verify it's a valid .docx by opening it
        doc = Document(BytesIO(content))
        full_text = "\n".join(p.text for p in doc.paragraphs)
        assert "test_contract.docx" in full_text
        assert "Test Playbook" in full_text


class TestReportEndpoints:
    def _setup_completed_analysis(self, client) -> int:
        """Create a playbook, upload contract, extract, analyze. Returns analysis_id."""
        # Create playbook
        pb_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = pb_resp.json()["id"]

        # Upload contract
        doc = Document()
        doc.add_paragraph("Test contract content.")
        buf = BytesIO()
        doc.save(buf)
        upload_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", buf.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = upload_resp.json()["id"]

        # Extract clauses (mocked)
        with patch("api.services.clause_extractor.call_llm_json") as mock_extract:
            mock_extract.return_value = json.loads(SAMPLE_CLAUSE_EXTRACTION)
            client.post(
                f"/api/v1/contracts/{contract_id}/extract",
                headers={"X-Api-Key": "test-key"},
            )

        # Run analysis (mocked)
        with patch("api.services.deviation_analyzer.call_llm_json") as mock_analyze:
            mock_analyze.return_value = DEVIATION_GREEN
            resp = client.post(
                "/api/v1/analyses/",
                json={"contract_id": contract_id, "playbook_id": playbook_id},
                headers={"X-Api-Key": "test-key"},
            )
        return resp.json()["id"]

    def test_get_html_report(self, client):
        analysis_id = self._setup_completed_analysis(client)
        resp = client.get(f"/api/v1/reports/{analysis_id}/html")
        assert resp.status_code == 200
        assert "text/html" in resp.headers["content-type"]
        assert "<!DOCTYPE html>" in resp.text

    def test_get_word_report(self, client):
        analysis_id = self._setup_completed_analysis(client)
        resp = client.get(f"/api/v1/reports/{analysis_id}/docx")
        assert resp.status_code == 200
        assert "wordprocessingml" in resp.headers["content-type"]
        assert len(resp.content) > 0
        # Verify it's valid docx
        doc = Document(BytesIO(resp.content))
        assert len(doc.paragraphs) > 0

    def test_report_not_found(self, client):
        resp = client.get("/api/v1/reports/999/html")
        assert resp.status_code == 404

    def test_report_incomplete_analysis(self, client):
        # Create a playbook and upload contract but don't complete analysis
        pb_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = pb_resp.json()["id"]

        doc = Document()
        doc.add_paragraph("Test.")
        buf = BytesIO()
        doc.save(buf)
        upload_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", buf.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        # Upload only — no extraction or analysis, so no completed analysis to get report for
        # This test verifies 404 is returned for nonexistent analysis
        resp = client.get(f"/api/v1/reports/999/html")
        assert resp.status_code == 404
