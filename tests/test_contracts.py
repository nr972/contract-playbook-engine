"""Tests for contract upload and clause extraction endpoints."""

from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from docx import Document

from tests.mocks.llm_responses import SAMPLE_CLAUSE_EXTRACTION


def _make_simple_docx() -> bytes:
    """Create a minimal .docx for upload testing."""
    doc = Document()
    doc.add_heading("Test Agreement", level=1)
    doc.add_paragraph("This is a test contract between Party A and Party B.")
    doc.add_heading("1. Indemnification", level=2)
    doc.add_paragraph("Party A shall indemnify Party B for all claims.")
    doc.add_heading("2. Limitation of Liability", level=2)
    doc.add_paragraph("Liability is capped at 12 months of fees.")
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


class TestUploadContract:
    def test_upload_valid_docx(self, client):
        content = _make_simple_docx()
        resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test_contract.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["filename"] == "test_contract.docx"
        assert data["status"] == "uploaded"
        assert data["clauses"] == []

    def test_upload_rejects_non_docx(self, client):
        resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.txt", b"Hello world", "text/plain")},
        )
        assert resp.status_code == 400
        assert "docx" in resp.json()["detail"].lower()

    def test_upload_rejects_empty_file(self, client):
        # Create an empty docx-like upload
        resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("empty.docx", b"", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        assert resp.status_code == 400

    def test_upload_sample_saas_contract(self, client):
        path = Path(__file__).resolve().parent.parent / "data" / "sample" / "sample_saas_contract.docx"
        if not path.exists():
            return
        resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("sample_saas_contract.docx", path.read_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "uploaded"


class TestListAndGetContracts:
    def test_list_empty(self, client):
        resp = client.get("/api/v1/contracts/")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_after_upload(self, client):
        content = _make_simple_docx()
        client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        resp = client.get("/api/v1/contracts/")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_get_contract(self, client):
        content = _make_simple_docx()
        create_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = create_resp.json()["id"]
        resp = client.get(f"/api/v1/contracts/{contract_id}")
        assert resp.status_code == 200
        assert resp.json()["filename"] == "test.docx"

    def test_get_nonexistent(self, client):
        resp = client.get("/api/v1/contracts/999")
        assert resp.status_code == 404


class TestDeleteContract:
    def test_delete_existing(self, client):
        content = _make_simple_docx()
        create_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = create_resp.json()["id"]
        resp = client.delete(f"/api/v1/contracts/{contract_id}")
        assert resp.status_code == 204

    def test_delete_nonexistent(self, client):
        resp = client.delete("/api/v1/contracts/999")
        assert resp.status_code == 404


class TestExtractClauses:
    def test_extract_with_mocked_llm(self, client):
        # Upload a contract first
        content = _make_simple_docx()
        create_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = create_resp.json()["id"]

        # Mock the LLM call and trigger extraction
        with patch("api.services.clause_extractor.call_llm_json") as mock_llm:
            import json
            mock_llm.return_value = json.loads(SAMPLE_CLAUSE_EXTRACTION)

            resp = client.post(
                f"/api/v1/contracts/{contract_id}/extract",
                headers={"X-Api-Key": "test-key-12345"},
            )

        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "extracted"
        assert data["clauses_extracted"] == 3
        assert data["clauses"][0]["clause_type"] == "indemnification"

    def test_extract_without_api_key(self, client):
        content = _make_simple_docx()
        create_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = create_resp.json()["id"]

        resp = client.post(f"/api/v1/contracts/{contract_id}/extract")
        assert resp.status_code == 401

    def test_extract_nonexistent_contract(self, client):
        resp = client.post(
            "/api/v1/contracts/999/extract",
            headers={"X-Api-Key": "test-key-12345"},
        )
        assert resp.status_code == 404

    def test_extract_updates_status(self, client):
        content = _make_simple_docx()
        create_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = create_resp.json()["id"]

        with patch("api.services.clause_extractor.call_llm_json") as mock_llm:
            import json
            mock_llm.return_value = json.loads(SAMPLE_CLAUSE_EXTRACTION)
            client.post(
                f"/api/v1/contracts/{contract_id}/extract",
                headers={"X-Api-Key": "test-key-12345"},
            )

        resp = client.get(f"/api/v1/contracts/{contract_id}")
        assert resp.json()["status"] == "extracted"
        assert len(resp.json()["clauses"]) == 3

    def test_re_extract_clears_old_clauses(self, client):
        content = _make_simple_docx()
        create_resp = client.post(
            "/api/v1/contracts/upload",
            files={"file": ("test.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        contract_id = create_resp.json()["id"]

        with patch("api.services.clause_extractor.call_llm_json") as mock_llm:
            import json
            mock_llm.return_value = json.loads(SAMPLE_CLAUSE_EXTRACTION)
            # Extract twice
            client.post(
                f"/api/v1/contracts/{contract_id}/extract",
                headers={"X-Api-Key": "test-key-12345"},
            )
            client.post(
                f"/api/v1/contracts/{contract_id}/extract",
                headers={"X-Api-Key": "test-key-12345"},
            )

        resp = client.get(f"/api/v1/contracts/{contract_id}")
        # Should still have exactly 3 clauses, not 6
        assert len(resp.json()["clauses"]) == 3


class TestLLMClientParsing:
    """Test the JSON parsing logic in the LLM client."""

    def test_parse_json_response_clean(self):
        from api.services.llm_client import parse_json_response
        result = parse_json_response('[{"key": "value"}]')
        assert result == [{"key": "value"}]

    def test_parse_json_response_fenced(self):
        from api.services.llm_client import parse_json_response
        result = parse_json_response('```json\n[{"key": "value"}]\n```')
        assert result == [{"key": "value"}]

    def test_parse_json_response_invalid(self):
        from api.services.llm_client import parse_json_response
        import pytest
        with pytest.raises(ValueError, match="Failed to parse"):
            parse_json_response("not json at all")
