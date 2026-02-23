"""Tests for deviation analysis endpoints and services."""

import json
from io import BytesIO
from unittest.mock import patch

from docx import Document

from api.services.deviation_analyzer import (
    compute_overall_risk_tier,
    generate_executive_summary,
)
from tests.mocks.llm_responses import (
    DEVIATION_GREEN,
    DEVIATION_RED,
    DEVIATION_YELLOW,
    SAMPLE_CLAUSE_EXTRACTION,
    make_deviation_response,
)


SAMPLE_PLAYBOOK = {
    "name": "Test Playbook",
    "description": "Test",
    "contract_type": "saas",
    "entries": [
        {
            "clause_type": "indemnification",
            "clause_display_name": "Indemnification",
            "approved_position": "Mutual indemnification for IP infringement.",
            "fallback_positions": ["Provider indemnifies for IP only."],
            "red_lines": ["Unlimited indemnification"],
            "escalation_trigger": "Escalate to VP Legal",
            "guidance_notes": "Push back on uncapped indemnity.",
        },
        {
            "clause_type": "limitation_of_liability",
            "clause_display_name": "Limitation of Liability",
            "approved_position": "Cap at 12 months of fees.",
            "fallback_positions": ["Cap at 24 months."],
            "red_lines": ["Unlimited liability"],
            "escalation_trigger": "Escalate to VP Legal",
            "guidance_notes": "Never accept unlimited.",
        },
        {
            "clause_type": "termination",
            "clause_display_name": "Termination",
            "approved_position": "30 days notice for material breach.",
            "fallback_positions": ["60 days notice for convenience."],
            "red_lines": ["Immediate termination with full refund"],
            "escalation_trigger": "Escalate to VP Legal",
            "guidance_notes": "No TFC in initial term.",
        },
    ],
}


def _make_simple_docx() -> bytes:
    doc = Document()
    doc.add_heading("Test Agreement", level=1)
    doc.add_paragraph("This is a test contract.")
    doc.add_heading("1. Indemnification", level=2)
    doc.add_paragraph("Indemnification clause text.")
    doc.add_heading("2. Limitation of Liability", level=2)
    doc.add_paragraph("Liability clause text.")
    doc.add_heading("3. Termination", level=2)
    doc.add_paragraph("Termination clause text.")
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _setup_contract_with_clauses(client):
    """Upload a contract and extract clauses (mocked). Returns (contract_id, playbook_id)."""
    # Create playbook
    pb_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
    playbook_id = pb_resp.json()["id"]

    # Upload contract
    content = _make_simple_docx()
    upload_resp = client.post(
        "/api/v1/contracts/upload",
        files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    contract_id = upload_resp.json()["id"]

    # Extract clauses (mocked)
    with patch("api.services.clause_extractor.call_llm_json") as mock_llm:
        mock_llm.return_value = json.loads(SAMPLE_CLAUSE_EXTRACTION)
        client.post(
            f"/api/v1/contracts/{contract_id}/extract",
            headers={"X-Api-Key": "test-key"},
        )

    return contract_id, playbook_id


class TestRunAnalysis:
    def test_full_analysis_pipeline(self, client):
        contract_id, playbook_id = _setup_contract_with_clauses(client)

        with patch("api.services.deviation_analyzer.call_llm_json") as mock_llm:
            mock_llm.side_effect = lambda **kwargs: make_deviation_response(
                # Extract clause_type from the user prompt
                _extract_clause_type_from_prompt(kwargs.get("user_prompt", ""))
            )

            resp = client.post(
                "/api/v1/analyses/",
                json={"contract_id": contract_id, "playbook_id": playbook_id},
                headers={"X-Api-Key": "test-key"},
            )

        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "complete"
        assert data["overall_risk_tier"] == "red"  # at least one red deviation
        assert len(data["deviations"]) == 3
        assert data["summary"] != ""

    def test_analysis_without_api_key(self, client):
        resp = client.post(
            "/api/v1/analyses/",
            json={"contract_id": 1, "playbook_id": 1},
        )
        assert resp.status_code == 401

    def test_analysis_contract_not_found(self, client):
        # Create a playbook
        pb_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = pb_resp.json()["id"]

        resp = client.post(
            "/api/v1/analyses/",
            json={"contract_id": 999, "playbook_id": playbook_id},
            headers={"X-Api-Key": "test-key"},
        )
        assert resp.status_code == 404

    def test_analysis_playbook_not_found(self, client):
        # Upload contract
        content = _make_simple_docx()
        upload_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = upload_resp.json()["id"]

        # Extract clauses first
        with patch("api.services.clause_extractor.call_llm_json") as mock_llm:
            mock_llm.return_value = json.loads(SAMPLE_CLAUSE_EXTRACTION)
            client.post(
                f"/api/v1/contracts/{contract_id}/extract",
                headers={"X-Api-Key": "test-key"},
            )

        resp = client.post(
            "/api/v1/analyses/",
            json={"contract_id": contract_id, "playbook_id": 999},
            headers={"X-Api-Key": "test-key"},
        )
        assert resp.status_code == 404

    def test_analysis_no_clauses(self, client):
        # Create playbook and upload contract without extracting clauses
        pb_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = pb_resp.json()["id"]

        content = _make_simple_docx()
        upload_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = upload_resp.json()["id"]

        resp = client.post(
            "/api/v1/analyses/",
            json={"contract_id": contract_id, "playbook_id": playbook_id},
            headers={"X-Api-Key": "test-key"},
        )
        assert resp.status_code == 409


class TestListAndGetAnalyses:
    def test_list_empty(self, client):
        resp = client.get("/api/v1/analyses/")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_get_analysis(self, client):
        contract_id, playbook_id = _setup_contract_with_clauses(client)

        with patch("api.services.deviation_analyzer.call_llm_json") as mock_llm:
            mock_llm.return_value = DEVIATION_GREEN
            create_resp = client.post(
                "/api/v1/analyses/",
                json={"contract_id": contract_id, "playbook_id": playbook_id},
                headers={"X-Api-Key": "test-key"},
            )

        analysis_id = create_resp.json()["id"]
        resp = client.get(f"/api/v1/analyses/{analysis_id}")
        assert resp.status_code == 200
        assert resp.json()["id"] == analysis_id

    def test_get_nonexistent(self, client):
        resp = client.get("/api/v1/analyses/999")
        assert resp.status_code == 404


class TestDeleteAnalysis:
    def test_delete_existing(self, client):
        contract_id, playbook_id = _setup_contract_with_clauses(client)

        with patch("api.services.deviation_analyzer.call_llm_json") as mock_llm:
            mock_llm.return_value = DEVIATION_GREEN
            create_resp = client.post(
                "/api/v1/analyses/",
                json={"contract_id": contract_id, "playbook_id": playbook_id},
                headers={"X-Api-Key": "test-key"},
            )

        analysis_id = create_resp.json()["id"]
        resp = client.delete(f"/api/v1/analyses/{analysis_id}")
        assert resp.status_code == 204

    def test_delete_nonexistent(self, client):
        resp = client.delete("/api/v1/analyses/999")
        assert resp.status_code == 404


class TestDeviationAnalyzerHelpers:
    def test_compute_overall_risk_tier_red(self):
        deviations = [
            {"risk_tier": "green"},
            {"risk_tier": "red"},
            {"risk_tier": "yellow"},
        ]
        assert compute_overall_risk_tier(deviations) == "red"

    def test_compute_overall_risk_tier_yellow(self):
        deviations = [
            {"risk_tier": "green"},
            {"risk_tier": "yellow"},
        ]
        assert compute_overall_risk_tier(deviations) == "yellow"

    def test_compute_overall_risk_tier_green(self):
        deviations = [
            {"risk_tier": "green"},
            {"risk_tier": "green"},
        ]
        assert compute_overall_risk_tier(deviations) == "green"

    def test_compute_overall_risk_tier_empty(self):
        assert compute_overall_risk_tier([]) == "green"

    def test_generate_executive_summary(self):
        deviations = [
            {"risk_tier": "green", "is_red_line_violation": False, "requires_escalation": False},
            {"risk_tier": "yellow", "is_red_line_violation": False, "requires_escalation": False},
            {"risk_tier": "red", "is_red_line_violation": True, "requires_escalation": True},
        ]
        summary = generate_executive_summary(deviations)
        assert "3 clause" in summary
        assert "1 high-risk" in summary
        assert "1 moderate-risk" in summary
        assert "1 red-line" in summary
        assert "1 clause(s) require escalation" in summary


def _extract_clause_type_from_prompt(prompt: str) -> str:
    """Helper to extract clause type from the LLM prompt for mock routing."""
    if "indemnification" in prompt.lower():
        return "indemnification"
    if "limitation" in prompt.lower() or "liability" in prompt.lower():
        return "limitation_of_liability"
    if "termination" in prompt.lower():
        return "termination"
    return "other"
